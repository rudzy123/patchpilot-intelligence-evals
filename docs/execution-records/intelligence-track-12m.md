# Intelligence Track 12M Execution Record

- **Session:** Intelligence Track 12M
- **Specification:** [docs/specs/intelligence-track-12m.md](../specs/intelligence-track-12m.md)
- **Branch:** `feat/intelligence-track-12m-cpu-provider-abi`
- **Status:** `passed`
- **Principal Architect review:** `accepted`
- **Final disposition:** `cpu-provider-abi-contract-corrected`
- **Canonical review digest:** `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`
- **Post-merge:** `pending`

Allowed states: `pending`, `passed`, `failed`, `blocked`, `withheld`, `not-applicable`, `superseded`.

The implementation verification passed. On 2026-12-12 the Principal Systems Architect accepted the correction. The final disposition is `cpu-provider-abi-contract-corrected`. The mechanism is `global-c-export`. The contract digest is `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`. The canonical review digest is `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`, produced by `review_digest`. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. Operational authority stays unchanged and withheld. This record does not authorize payload transfer, an attempt, operator approval, a library load, a session, or Run. The outcome commit has not been created. Post-merge fields stay pending.

The decision record is [docs/architecture/cpu-provider-abi-contract.md](../architecture/cpu-provider-abi-contract.md). The sealed contract is [cpu-provider-abi-contract.json](../../candidates/authorization/cpu-provider-abi-contract.json). The acceptance is [track12m-implementation-review.md](../provenance/track12m-implementation-review.md). The Track 12L failure record stays unchanged: [track12l-implementation-review.md](../provenance/track12l-implementation-review.md).

## 1. Baseline and ancestry

| Evidence | Required | Observed | Status |
|---|---|---|---|
| Authority commit parent equals origin/main | true | `HEAD` `416882921fa442d63ceda0edb0dc3df7e4945557`; `HEAD^` and `origin/main` are both `0901b175b2edc92f42b46e7c107a9fdaa15c2132` | passed |
| Track 12L merged review digest | `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2` | `track12l-implementation-review-validation` returned that digest and verdict `RUNTIME ACQUISITION FAILED` | passed |
| Track 12L attempt consumed | true | local record `candidates/local-records/track12l-attempt-consumed.json` is 97 bytes, mode `0600`, SHA-256 `cd205c10fe05ab59ebcc5804ec89602201f384b4c686660f258ba59a59df7935`, and records `consumed` true for attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` | passed |
| Runtime archive/library/closure unchanged | true | archive SHA-256 `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`, 11,413,655 bytes; library SHA-256 `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`, 29,345,384 bytes | passed |
| Candidate transfer/session/Run | none | candidate quarantine empty; `candidateExecuted` false; `runInvoked` false | passed |
| Dependencies/lockfile unchanged | true | `pyproject.toml` and `uv.lock` are absent from `git diff` | passed |

Authority commit is `docs(spec): define Intelligence Track 12M`. The working tree contains this session's Track 12M files. `AGENTS.md` adds the Track 12M acceptance paragraph. Historical Track 12L provenance, the Track 12L review JSON, and the Track 12L schema are absent from the diff.

The preserved attempt root `/var/tmp/patchpilot-evals-track12l/fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` was read and was not modified. It contains `runtime-staging` and an empty `candidate-quarantine` (mode `0700`). `runtime-verified` and `candidate-verified` are absent. The payload files are `LICENSE`, `ThirdPartyNotices.txt`, `libonnxruntime.so.1.31.1`, and `include/onnxruntime_c_api.h`. `include/cpu_provider_factory.h` is not written there.

The dependency-closure digest `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd` was not recomputed by loading the library. This session did not rerun the closure walker. The sealed Track 12L value stays the historical closure identity.

## 2. ABI evidence

- Pinned C API header: archive and payload member `include/onnxruntime_c_api.h`, 422,790 bytes, SHA-256 `43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa`. The UTF-8 text hash equals the file hash.
- Header version: `ORT_API_VERSION` 31. Provenance is the preserved Track 12L archive whose SHA-256 matches the sealed runtime identity. The file was read from the payload. It was not downloaded again.
- `OrtApi` table slot count: 417, from `ort_api_indices` on that header.
- CPU slot in `OrtApi`: absent. `SessionOptionsAppendExecutionProvider_CPU` is not a table member.
- Status slots present: `GetErrorCode` index 1, `GetErrorMessage` index 2, `ReleaseStatus` index 93.
- Related slots present and unused for this binding: `SessionOptionsAppendExecutionProvider` index 216, `SessionOptionsAppendExecutionProvider_V2` index 304, `SessionOptionsAppendExecutionProvider_CUDA` index 152, `EnableCpuMemArena` index 18, `DisableCpuMemArena` index 19.
- Global CPU name in the C API header: one occurrence, inside the `CreateSessionOptions` documentation comment. That comment is not the invocation contract.
- Exact declaration: archive member `include/cpu_provider_factory.h`, 397 bytes, SHA-256 `0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47`. The member was read in memory and was not extracted to disk. The declaration is `ORT_EXPORT` plus `ORT_API_STATUS(OrtSessionOptionsAppendExecutionProvider_CPU, _In_ OrtSessionOptions* options, int use_arena)` inside `extern "C"`, with `ORT_ALL_ARGS_NONNULL`.
- Return type: `OrtStatusPtr`. On the non-`_MSC_VER` branch that typedef is `OrtStatus*`.
- Argument types: non-null `OrtSessionOptions*` and `int use_arena`. Zero means the arena is off. Any non-zero value means the arena is on. The contract value is `1`.
- Calling convention: the non-Windows branch sets `ORT_API_CALL` to an empty macro. `ORT_EXPORT` under `__GNUC__` is `__attribute__((visibility("default")))`. `NO_EXCEPTION` is empty in C and `noexcept` in C++. `ORT_MUST_USE_RESULT` is `warn_unused_result`. The Windows `__stdcall` branch does not apply to this Linux x64 package. The empty `ORT_API_CALL` leaves the platform C ABI, which for this ELF x86-64 library is the System V AMD64 ABI.
- Export visibility and version: `readelf -Ws` and `nm -D` both show `FUNC` `GLOBAL` `OrtGetApiBase@@VERS_1.31.1` and `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`. The `@@` form is the default GNU version `VERS_1.31.1`. No other dynamic `ExecutionProvider` symbol was present. The library was not loaded.
- Dynamic dependencies: `libdl.so.2`, `librt.so.1`, `libpthread.so.0`, `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`, `libc.so.6`, and `ld-linux-x86-64.so.2`. SONAME is `libonnxruntime.so.1`. `libonnxruntime_providers_shared.so` is an archive member and is not a `NEEDED` entry. It stays unextracted.
- Status ownership: a null `OrtStatus*` is success and is not released. A non-null status is owned by the caller. `GetErrorCode` and `GetErrorMessage` may read it. The message pointer is owned by the status and is not freed. `ReleaseStatus` releases the status. The caller owns `options` and releases it with `ReleaseSessionOptions`.
- CPU-default behavior: the `CreateSessionOptions` comment says the internal CPU provider is used when no provider function is called. That comment does not bind this exported function.
- Generic provider API: `SessionOptionsAppendExecutionProvider` lists QNN, OpenVINO, XNNPACK, WebNN, WebGPU, Azure, JS, VitisAI, and CoreML. Its note says a dedicated `SessionOptionsAppendExecutionProvider_<provider name>` function is used when one exists. `CPUExecutionProvider` is absent from that list.
- C++ wrapper: archive member `include/onnxruntime_cxx_inline.h`, 164,869 bytes, SHA-256 `908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be`. `AppendExecutionProvider_CPU` calls `OrtSessionOptionsAppendExecutionProvider_CPU(this->p_, use_arena)`. `AppendExecutionProvider_CUDA` calls `GetApi().SessionOptionsAppendExecutionProvider_CUDA`. The wrapper was read in memory and was not extracted.
- Implementation body: `onnxruntime/core/providers/cpu/cpu_provider_factory.cc` at commit `6af1a932e2286d5c58166085d24c68783033edee` was read during this session. The body pushes `CPUProviderFactoryCreator::Create(use_arena)` and returns `nullptr`. No digest of that source file was recorded. It was not compiled or called. `implementationExecuted` stays false.

## 3. Architecture decision

- Selected disposition: `cpu-provider-abi-contract-corrected`
- Chosen mechanism: `global-c-export`
- Rejected alternatives:
  - `ort-api-table-slot`: the 417-slot table has no `SessionOptionsAppendExecutionProvider_CPU` member.
  - `generic-append-api`: the generic append list omits `CPUExecutionProvider` and points to a dedicated function when one exists.
  - `version-two-device-append`: `SessionOptionsAppendExecutionProvider_V2` binds caller-selected `OrtEpDevice` values.
  - `cpu-default-without-registration`: the `CreateSessionOptions` comment describes an uncalled-provider default and does not declare this function.
  - `cxx-wrapper-as-table-slot`: the wrapper calls the global C function. CUDA in the same wrapper uses an `OrtApi` slot.
  - `symbol-without-declaration`: the versioned symbol identifies the export. The factory header supplies the arguments, return type, calling convention, and ownership.
- CPU-only enforcement: provider registration for the future proof is this one function. Any other exported `ExecutionProvider` symbol fails the contract. `providers_shared` is not extracted and is not a `NEEDED` dependency. The proof arguments carry `use_arena=1` and the status slots. They carry no CPU `OrtApi` index. A later no-Run proof still has to show the session provider list is only `CPUExecutionProvider`. This session did not create a session.
- No-Run enforcement: proof argument names exclude `Run`. The child source guard stays in place. Tests do not call the child `main` and do not load `libonnxruntime.so.1.31.1`. `runInvoked` stays false.
- Future dynamic no-Run proof prerequisites: a fresh plan and a fresh operator checkpoint; revalidation of runtime source authority and the archive, library, and closure digests; revalidation of both header digests, the versioned CPU symbol, and the absence of every other `ExecutionProvider` export; the recorded System V prototype with release of a non-null status and no free of its message; a CPU-only provider list with no `Run` and no provider plugin; the consumed attempt stays consumed.
- Decision digest: `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`

`providerBindingDynamicallyVerified` stays false. `dynamicVerificationPerformed` stays false. `libraryLoadedByThisContract` stays false. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. The acceptance `reviewStatus` is `accepted-by-principal-systems-architect`.

## 4. Implementation phases

| Task | Outcome | Evidence | Status |
|---|---|---|---|
| Baseline | ancestry and frozen identities matched | section 1 | passed |
| Header/symbol inspection | factory declaration plus versioned symbol | section 2 | passed |
| ABI decision | `global-c-export` | section 3 | passed |
| Bounded correction | executor requires the declared global function | `require_cpu_provider_abi` | passed |
| Synthetic tests | 12 contract tests, then the full suite | section 5 | passed |
| Durable evidence | contract, schema, and architecture note | digest `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66` | passed |
| Verification | gates in section 7 | exit 0 | passed |
| Architect handoff | this record | review pending | passed |

The live executor reads the factory header in memory, checks the pinned C API digest, the 417-slot layout, the absent CPU table member, and the versioned symbol, then continues to the existing closure check. A mismatch raises `provider-unresolved`. The future child binds `OrtSessionOptionsAppendExecutionProvider_CPU` with argument types `c_void_p` and `c_int` and result type `c_void_p`. A null result is success. A non-null result is released through `GetErrorCode`, `GetErrorMessage`, and `ReleaseStatus`. The child was not executed.

## 5. Synthetic regression coverage

| Test category | Result | Evidence |
|---|---|---|
| Exact signature and symbol identity | passed | `test_factory_header_matches_the_archive_digest`, `test_exact_declaration_and_symbol_identity_are_accepted` |
| Missing/wrong symbol or version | passed | `test_missing_or_wrong_symbol_version_fails_closed` |
| Wrong ABI/table slot rejected | passed | `test_wrong_table_slot_and_layout_are_rejected`, `test_declaration_and_pinned_digest_fail_closed` |
| CPU-only allowlist | passed | `test_unexpected_provider_export_is_rejected`, `test_extract_reads_the_factory_header_without_writing_it` |
| Status/error handling and lifetime | passed | `test_status_lifetime_releases_only_a_failed_status`, `test_synthetic_invocation_keeps_options_and_rejects_a_bad_call` |
| No-Run and no-session boundary | passed | `test_no_run_arguments_and_consumed_attempt_stay_closed`, `test_contract_record_and_validator_do_not_authorize_execution` |
| Consumed attempt protection | passed | `attempt_may_resume` returns false; `test_extract_rejects_a_misplaced_factory_header` |

`uv run pytest -q` then reported 1204 passed and exited 0 in 730.01 seconds. The progress display contained only passing results. The tests use synthetic headers, symbol text, and archive fixtures. They do not load the preserved library.

## 6. Files changed and deviations

| Path | Purpose | Within scope | Notes |
|---|---|---|---|
| `src/patchpilot_intelligence_evals/cpu_provider_abi.py` | ABI contract | yes | reads supplied text; the CPU identity must be the strong global function; every other provider export fails closed |
| `src/patchpilot_intelligence_evals/cpu_provider_abi_cli.py` | `cpu-provider-abi-validation` | yes | no execute command |
| `candidates/authorization/cpu-provider-abi-contract.json` | sealed contract | yes | digest `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66` |
| `schemas/cpu-provider-abi-contract.schema.json` | closed schema | yes | |
| `docs/architecture/cpu-provider-abi-contract.md` | decision note | yes | |
| `docs/execution-records/intelligence-track-12m.md` | this record | yes | |
| `src/patchpilot_intelligence_evals/restored_source_execution.py` | reusable executor binding | yes | historical attempt id stays consumed |
| `src/patchpilot_intelligence_evals/restored_source_load_main.py` | future child prototype | yes | `main` was not called |
| `src/patchpilot_intelligence_evals/cli.py` | command registration | yes | |
| `src/patchpilot_intelligence_evals/schemas.py` | schema registry | yes | |
| `tests/test_cpu_provider_abi.py` | synthetic coverage | yes | |
| `tests/test_track12l_implementation_review.py` | historical review lock | yes | `executorProviderBindingModified` stays false |
| `tests/test_repository.py` | command and document inventory | yes | |
| `tests/test_workflows.py` | workflow command order | yes | |
| `.github/workflows/validate.yml` | repository contract step | yes | validator only |
| `README.md` | accepted-review summary | yes | |
| `docs/provenance/track12m-implementation-review.md` | acceptance narrative | yes | |
| `candidates/authorization/track12m-implementation-review.json` | sealed review | yes | digest produced by `review_digest` |
| `schemas/track12m-implementation-review.schema.json` | closed review schema | yes | |
| `src/patchpilot_intelligence_evals/track12m_implementation_review.py` | review builder | yes | |
| `src/patchpilot_intelligence_evals/track12m_review_cli.py` | review validator | yes | no execute command |
| `tests/test_track12m_implementation_review.py` | review lock | yes | |
| `AGENTS.md` | acceptance rule | yes | |

| Deviation | Authority impact | Decision | Approved by | Status |
|---|---|---|---|---|
| none | none | the committed specification stayed the plan | Principal Systems Architect | accepted |
| first symbol classifier ignored weak and IFUNC exports, and accepted a weak or IFUNC CPU symbol with the pinned name | none; CPU-only rule unchanged | require the CPU identity to be nm `T` or readelf `FUNC` `GLOBAL` `DEFAULT`; reject every other provider export, including nm `W` and `I` and readelf `WEAK` and `IFUNC` | review session after independent verification | corrected |

## 7. Verification gate

These results are from the Principal Architect review session on 2026-12-12. `mypy` is strict.

| Gate | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages | `Checked 17 packages in 0.13ms` |
| `uv run ruff format --check .` | 0 | passed | 788 files | `788 files already formatted` |
| `uv run ruff check .` | 0 | passed | all checks passed | |
| `uv run mypy src tests` | 0 | passed | 508 source files | `Success: no issues found` |
| `uv run pytest` | 0 | passed | 1207 passed; elapsed 739.55s | 1207 progress marks reached 100% after the strong global CPU identity requirement; no live library load |
| `cpu-provider-abi-validation` | 0 | passed | contract `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66` | status `ok`; disposition `cpu-provider-abi-contract-corrected`; contract `reviewStatus` stays `pending-principal-architect-review`; `libraryLoadedByThisContract` false |
| Track 12M implementation-review validation | 0 | passed | review `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412` | verdict `CPU PROVIDER ABI CONTRACT CORRECTED`; `providerBindingDynamicallyVerified` false; `runInvoked` false |
| Track 12L implementation-review validation | 0 | passed | review `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2` | verdict `RUNTIME ACQUISITION FAILED`; `runInvoked` false; quarantine `empty` |
| All merged validators | 0 | passed | 237 argument-free workflow commands, 0 failed | rerun elapsed 930.69s; in-process `main` |
| Corpus validation | 0 | passed | `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`; 24 cases | status `pass` |
| Baseline evaluation | 0 | passed | `productionReady` false | the result has no status field |
| Fixture, comparison, and calibration validation | 0 | passed | calibration digest `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f` | fresh ignored `build/track12m-review`; 8 manifests; 8 result validations; comparison `winner` null; calibration `not-approved`; `productionReady` false |
| Workflow-policy validation | 0 | passed | 3 workflows; 5 pinned actions | status `ok`; `productionReady` false; ruleset `not-applied` |
| Dependency-architecture-policy validation | 0 | passed | 19 packages; denied 0 | status `ok`; `productionReady` false |
| Docs/relative links | 0 | passed | `test_relative_links_resolve` | rerun after this table |
| Prohibited-artifact scan | 0 | passed | payload names absent | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean | rerun after this table |

No execute or acquire command was run. `restored-source-acquisition-plan-validation` and `restored-source-preflight-validation` returned status `ok` with `acquisitionAuthorized` false and `payloadTransferAuthorized` false. `pyproject.toml` and `uv.lock` have no diff.

## 8. Scope and mutation proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Runtime/candidate payload transferred | 0 | archive byte count remains 11,413,655; quarantine remains empty; candidate bytes in the contract are 0 | passed |
| Consumed attempt mutated | false | payload file set and digests rechecked after inspection; factory header was not written into the attempt | passed |
| External root created/cleaned | false | the existing root was read; no new root was created | passed |
| Real runtime library loaded | false | `readelf` and `nm -D` parsed the file; no `dlopen` and no `CDLL` of the preserved library | passed |
| Graph/session/Run | false | `sessionCreated` false; `runInvoked` false; child `main` was not called | passed |
| Operator approval issued | false | `operatorApproval` stays `not-issued`; `attemptId` stays `not-issued` | passed |
| Dependency/lockfile changed | false | `pyproject.toml` and `uv.lock` have no diff | passed |
| Historical artifact changed | false | Track 12L review digest recomputed to the sealed value; those historical paths are absent from `git diff` | passed |

## 9. Independent verification

- Independent verifier: a fresh read-only reviewer that did not own the implementation or this review update.
- The first pass confirmed the header identities, the strong global CPU symbol on the preserved library, the absent CPU OrtApi member, the executor binding, the no-Run prohibition, the consumed Track 12L attempt, and the frozen authority. It failed CPU-only enforcement: nm `W` and `I` provider exports, and readelf `WEAK` and `IFUNC` provider exports, were accepted. A second check then showed that a weak or IFUNC CPU symbol with the pinned name was also accepted.
- The review session closed both gaps in `require_symbol_identity`. The required CPU identity is one nm `T` symbol, or one readelf `FUNC` row with `GLOBAL` binding and `DEFAULT` visibility. Every other provider export fails closed, including nm `W` and `I` and readelf `WEAK` and `IFUNC`. The contract digest and the review digest were not changed.
- The confirming pass, after that correction, passed all ten checks: the three header identities hashed in memory from the preserved archive, the single strong `T` CPU export, OrtApi version 31 with 417 slots and no CPU table member, the global-export executor contract, CPU-only enforcement on the eight specified synthetic exports, the regression tests, the no-Run prohibition, the unchanged consumed attempt, and the frozen authority fields. The library was not loaded. No project file changed during that pass.
- Fingerprints before that confirming pass, recomputed afterward with the same three hashes:
  - `git status --short --branch` SHA-256 `bf58560bc92f2eecf82a8360929d56e469043ddccf30b32187ea546efbff09a4`, 1,147 bytes
  - `git diff HEAD` SHA-256 `4b6cc4f23d1f0c6426336f052cf72bb00742ee1a8035038de0ae4255cb135ced`, 71,162 bytes
  - untracked content inventory SHA-256 `37581c3f63008e14bd945a1e348976cce702c44bf735831c8f5f4d08006856d0`, 121,607 bytes, 12 files
- Those fingerprints describe the tree before this subsection replaced the earlier fingerprint lines. The read-only pass left the fingerprints unchanged. This subsection was written after that match.
- `git diff --check` and `test_relative_links_resolve` both exited 0 after this subsection was written.
- Blocking findings: none
- Result: `pass`

## 10. Principal Architect review

- Status: `accepted`
- Review status: `accepted-by-principal-systems-architect`
- Verdict: `CPU PROVIDER ABI CONTRACT CORRECTED`
- Final disposition: `cpu-provider-abi-contract-corrected`
- Bounded corrections: none
- Canonical review digest: `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`
- Final independent verification: recorded in section 9 after this acceptance was sealed

## 11. Final authority state

```text
cpuProviderAbiDisposition: cpu-provider-abi-contract-corrected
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
productionReady: false
```

`calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `consumedAttemptReusable` stays false. `attemptMayResume` stays false. The sealed contract field `reviewStatus` stays `pending-principal-architect-review`. Operational authority is unchanged and withheld. Post-merge fields stay pending.

## 12. Proposed outcome commit and PR

- Outcome commit: `fix(evals): correct ONNX Runtime CPU provider ABI contract` (accepted, not yet created)
- PR: `Correct ONNX Runtime CPU provider ABI contract`
- Required checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review
- Post-merge PR/SHA/checks/main synchronization: `pending`

This session stops before commit, push, pull request, merge, release, and deploy.
