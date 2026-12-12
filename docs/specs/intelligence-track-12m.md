# Intelligence Track 12M: ONNX Runtime CPU Provider ABI Correction

> **Authority:** This committed Session specification is the execution contract. It is subordinate to repository governance and security rules. A conflict requires a stop and Principal Architect review. No acquisition or execution authority is granted.

## 1. Mission and baseline

Resolve the exact CPU execution-provider registration ABI for the pinned ONNX Runtime **v1.31.1** Linux x64 runtime and prospectively correct the reusable Track 12L executor contract. Use the existing pinned header and historical inspection evidence, plus first-party documentation or metadata as necessary. **Do not use the consumed Track 12L attempt for execution or mutation.**

Track 12L ended `RUNTIME ACQUISITION FAILED` / `provider-unresolved`. Its approved attempt was consumed. The runtime archive, library, and dependency closure matched their sealed identities. The `OrtApi` table had 417 slots and lacked `SessionOptionsAppendExecutionProvider_CPU`; the library exported `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`. No candidate bytes were accepted, no session was created, and `Run` was not called. These observations do **not** establish a safe calling convention or provider registration mechanism.

- Repository: `patchpilot-intelligence-evals`
- Branch: `feat/intelligence-track-12m-cpu-provider-abi`
- Authority commit: `docs(spec): define Intelligence Track 12M`
- Proposed outcome commit (subject to review): `fix(evals): correct ONNX Runtime CPU provider ABI contract`
- Before implementation, require clean authority commit and `git rev-parse HEAD^ == git rev-parse origin/main`; verify Track 12L merged review and no current acquisition authority.

## 2. Immutable identities and boundaries

- ONNX Runtime version: `v1.31.1`
- Archive SHA-256: `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Library: `libonnxruntime.so.1.31.1`
- Library SHA-256: `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Track 12L review digest: `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2`
- Track 12L attempt: consumed and non-reusable; preserve all local and committed evidence.

**Absolutely prohibited:** payload download or transfer; mutation, movement, chmod, cleanup, or execution of the consumed attempt; creation of external roots; runtime library loading for functional proof; ONNX graph loading; session creation; `Run`; tokenization; model inference; operator approval; commit, push, PR, merge, release, or deployment by Cursor.

Read-only inspection of existing header text, recorded ELF symbol output, source code, and sealed digests is permitted. No new runtime or candidate package may be installed.

## 3. Architecture decision to establish

The implementation must distinguish:

1. Functions declared as members of `OrtApi`, accessed through its versioned function-pointer table.
2. Standalone exported C ABI functions resolved by exact library symbol.
3. CPU default-provider behavior when no explicit provider is appended.
4. Generic provider-append APIs, only if actually declared by the **pinned v1.31.1 header**.

Do **not** infer that a C++ wrapper method implies an `OrtApi` table slot. Do **not** infer that a global ELF symbol alone proves an ABI-safe call. Current public documentation is explanatory only; the pinned header and exact archive/library identity govern this Session. Official ONNX Runtime docs describe CPU as a default/fallback provider, but this does not independently prove the behavior of the pinned C ABI.

### Required proof for any proposed binding

- Exact declaration, including return type, argument types, calling-convention macro, visibility, and symbol name.
- The version and header/source identity from which the declaration was obtained.
- Whether the function is a global export, `OrtApi` member, or another documented mechanism.
- Exact symbol-version evidence and any portability limitations.
- Ownership/lifetime of `OrtSessionOptions` and `OrtStatus`, including error extraction and release.
- CPU-only allowlist, with explicit rejection of CUDA, TensorRT, ROCm, plugin and custom-op paths.
- Whether explicit CPU registration is necessary at all for this contract; if not, document a safer default-provider design and how a later no-Run session proof will verify it.

If these facts cannot be proven without loading or executing the runtime, choose `abi-authority-unresolved` and stop. A successful static ABI review must **not** claim provider registration, session creation, or model compatibility has been tested.

## 4. Required engineering changes

Within the existing reusable acquisition executor and associated tests:

- Remove the invalid requirement that `SessionOptionsAppendExecutionProvider_CPU` must be a named `OrtApi` table member.
- Implement **only** the proven mechanism. If direct global-symbol invocation is chosen, bind the exact C signature and calling convention, validate symbol identity, and fail closed on mismatch. If CPU-default behavior is chosen, do not silently enable fallback to non-CPU providers.
- Preserve version, archive, library, dependency, provider and historical-attempt identity checks.
- Separate static ABI inspection from future dynamic no-Run load proof.
- Keep `Run` and any equivalent inference entry points prohibited in the later execution contract.
- Add deterministic synthetic fixtures for correct ABI, missing symbol, wrong signature/version, unexpected provider, status/error handling, and no-Run prohibition. Do not call the real shared library in tests.
- Do not rewrite historical Track 12L evidence or turn its failed attempt into a success.
- Reuse existing schemas and validators where possible; avoid a new schema for every narrative field.

## 5. Authority and stop conditions

**Allowed:** inspect the pinned header and existing symbol evidence; amend reusable executor/provider-binding code; add bounded schemas/records if necessary; focused synthetic tests; architecture notes; validators; execution-record updates.

**Stop immediately if:** the header identity is uncertain; required signature or calling convention is ambiguous; safe CPU-only enforcement cannot be specified; a new dependency or payload is needed; a real library load/session/`Run` would be required; historical attempt state would change; or the proposed correction expands authority.

Final disposition exactly one:

- `cpu-provider-abi-contract-corrected`
- `cpu-default-provider-contract-selected`
- `abi-authority-unresolved`
- `blocked-by-unresolved-authority`

Even a corrected contract authorizes **no** acquisition or execution. A later fresh plan, preflight, checkpoint and Rudolf's explicit operator approval are mandatory.

## 6. Ordered tasks

1. **Baseline:** read all `AGENTS.md`, repository security/governance, Track 12L spec, execution record, closeout and review; prove clean ancestry and frozen authority.
2. **Header and symbol inspection:** extract exact pinned declarations and read-only historical symbol evidence; establish provenance and ABI classification.
3. **Architecture decision:** compare direct export, default CPU behavior, and any proven generic API; choose one safe mechanism or stop with unresolved disposition.
4. **Bounded implementation:** correct reusable executor contract without loading the library, touching external artifacts, or widening providers.
5. **Synthetic regression coverage:** positive and negative ABI fixtures, CPU-only constraints, error/ownership behavior, no-Run guard, and consumed-attempt protection.
6. **Durable decision evidence:** create a concise ABI contract/decision record, future no-Run proof prerequisites, and update the execution record with real results.
7. **Verification:** frozen sync, Ruff format/lint, strict mypy, complete pytest, Track 12L review validator, all merged validators, workflow/dependency policies, docs/links, prohibited-artifact scan, `git diff --check`, and fresh independent read-only verification.
8. **Handoff:** report exact chosen ABI, evidence, code/tests, limitations, deviations, verification, final frozen authority, and proposed outcome commit; stop before commit.

## 7. Acceptance criteria

- All exact runtime identities and Track 12L failure evidence remain unchanged.
- Chosen ABI mechanism is supported by an exact pinned header declaration and compatible symbol evidence, or disposition explicitly remains unresolved.
- No nonexistent `OrtApi` CPU slot is required.
- CPU-only and no-Run boundaries are testable and fail closed.
- No runtime/candidate bytes are transferred; no real library is loaded; no session is created.
- No dependency/lockfile change or external-root mutation.
- All required tests and validators pass; an independent verifier observes no project-file change.
- The execution record contains no invented success evidence and post-merge fields remain pending.

## 8. Handoff and review boundary

Return the baseline/ancestry, header and symbol provenance, exact signature/calling convention, chosen mechanism, rejected alternatives, files changed, synthetic tests, validation outcomes, independent findings, deviations, and next-Session recommendation.

Final handoff ends exactly one of:

`INTELLIGENCE TRACK 12M READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

`INTELLIGENCE TRACK 12M BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`

Copilot performs Principal Architect review. A **new, separate Cursor Agent chat** applies only authorized review corrections and performs final verification. Rudolf controls outcome commit, protected PR, merge and main synchronization.
