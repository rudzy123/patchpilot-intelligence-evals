# Intelligence Track 12N: Corrected-ABI Controlled Acquisition and No-Run Qualification

> **Authority:** This committed Session specification governs Track 12N only. Repository security rules, accepted historical seals, and operator approvals take precedence. A conflict means STOP. No successful outcome is assumed.

## 1. Mission and baseline

Acquire and verify the exact pinned ONNX Runtime v1.31.1 and SmolLM3 q4 candidate under a **new, single-use attempt**, then perform graph inspection and CPU-only session creation without `Run`. Seal and atomically promote only after every gate passes. Use the corrected CPU-provider global C export contract from merged Track 12M.

- Repository: `patchpilot-intelligence-evals` only.
- Branch: `feat/intelligence-track-12n-corrected-abi-acquisition`.
- Authority commit: `docs(spec): define Intelligence Track 12N`.
- Outcome commit, only if successful and approved: `feat(evals): verify SmolLM3 q4 with corrected CPU ABI`.
- Before editing: confirm synchronized clean main before branching; after authority commit, `HEAD^ == origin/main`; verify Track 12M merged and its implementation-review validator passes.
- Historical Track 12L outcome: `runtime-acquisition-failed`, `provider-unresolved`; attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` **consumed and non-reusable**. Its verified archive/library and failed records are evidence, not executable inputs or reusable approval.

## 2. Governing identities

Recompute and bind these from the merged repository. Stop if any differs.

### Runtime

- Version: ONNX Runtime `v1.31.1`, Linux x64 CPU.
- Source authority digest: `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`.
- Source evidence-set digest: `0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d`.
- Git tag: `refs/tags/v1.31.1`, lightweight, commit `6af1a932e2286d5c58166085d24c68783033edee`.
- Release ID `424667771`, asset ID `679207935`, name `onnxruntime-linux-x64-1.31.1.tgz`.
- Archive: 11,413,655 bytes, SHA-256 `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`.
- Library: `libonnxruntime.so.1.31.1`, SHA-256 `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`.
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`.
- Provider: `CPUExecutionProvider` only.

### Corrected CPU ABI

- Track 12M ABI contract digest: `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`.
- `cpu_provider_factory.h` SHA-256 `0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47`.
- `onnxruntime_c_api.h` SHA-256 `43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa`.
- CPU registration: **global C export** `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`, signature `OrtStatus* (OrtSessionOptions*, int)`, System V AMD64, `use_arena=1`.
- No `OrtApi` CPU table slot is required. `OrtStatus* == NULL` means success; non-null status is inspected and released through the pinned API.
- **Dynamic provider registration remains unverified until this Session's approved no-Run proof.**

### Candidate

- Repository: `HuggingFaceTB/SmolLM3-3B-ONNX`.
- Revision: `583cadea149c60c0a737786f61ace5775e165d99`, q4 ONNX.
- Inventory digest: `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`.
- Rendering protocol digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`.
- Exactly eight files, 2,854,440,223 logical bytes:

| Path | Expected bytes | Additional identity |
|---|---:|---|
| `onnx/model_q4.onnx` | 300,023 | SHA-256 `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | SHA-256 `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | 11,574,059 | SHA-256 `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | 56,919 | local SHA-256 required |
| `chat_template.jinja` | 5,575 | SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` |
| `config.json` | 2,056 | local SHA-256 required |
| `special_tokens_map.json` | 289 | local SHA-256 required |
| `generation_config.json` | 182 | local SHA-256 required |

## 3. Two-phase authority boundary

### Phase A: Planning and read-only preflight (Tasks 1–3)

Permitted: inspect repository authority, prepare a new immutable plan and canonical digest, validate ABI fixture and plan contract, query **metadata-only** official runtime endpoints, perform zero-body candidate/runtime route observation, check historical manifests, measure disk/device/root-parent safety, generate a fresh unconsumed attempt ID, and write a machine-specific local checkpoint plus redacted repository summary.

Before approval:

- no binary payload GET or accepted body bytes;
- no staging, quarantine, verified, cache, or result root created;
- no runtime library or graph loaded;
- no session created, no `Run`;
- no operator approval inferred.

**Mandatory stop:** return the exact plan digest, checkpoint digest, attempt ID, proposed roots, route observations, free-space/device evidence, historical manifests, and ABI contract; end `INTELLIGENCE TRACK 12N AWAITS OPERATOR APPROVAL`.

### Phase B: Approved single-use acquisition (Tasks 4–8)

Only after Copilot Principal Architect checkpoint review and **Rudolf's explicit approval** bound to the exact plan/checkpoint/attempt/roots/routes/storage/runtime/candidate identities may Cursor continue. Approval must be recorded locally and validated before creating any root or accepting body byte one. Approval cannot be transferred to another attempt.

Any changed identity, route, path, host, free-space condition, or historical manifest invalidates the approval and stops the attempt. No automatic retry, resume, replacement attempt, or approval reuse.

## 4. Plan and preflight acceptance

The replacement plan must bind the corrected Track 12M ABI, sealed runtime source, candidate inventory and routes, transfer limits, storage, historical integrity, state machine, no-Run proof, sealing, promotion, recovery and cleanup. Use the repository's canonical digest function; exclude machine paths, timestamps, entropy, signed URLs, operator identity, and device IDs.

Preflight must:

1. Recompute Track 12K source authority, Track 12M ABI contract, candidate and rendering identities, and relevant historical review seals.
2. Revalidate the non-immutable GitHub lightweight tag, commit/tree/parent, release ID, asset ID/name/state/size/digest, uniqueness, draft/prerelease state, without binary body acceptance.
3. Re-observe exact approved runtime route and three LFS/five Git-metadata candidate routes; preserve exact route classes and one-redirect bound; no signed query persistence.
4. Prove historical payload/evidence manifests unchanged and no writable acquisition or cleanup authority over historical roots.
5. Measure actual free space against the **recomputed sealed floor including runtime staging and reserve** (previous observation: 7,655,573,384 bytes; do not treat this as a substitute for current policy calculation).
6. Propose four new, absent, symlink-free, operator-controlled external roots; prove each staging/verified promotion pair is on the same filesystem; never reuse Track 12L paths.
7. Confirm quiet-host conditions and resource isolation prerequisites; capture actual host observations only in local redacted evidence.
8. Generate a unique unconsumed attempt ID and machine-specific checkpoint; stop.

If a route cannot be safely observed without accepting binary body bytes, stop and report the gap rather than using an unapproved method.

## 5. Post-approval acquisition and no-Run proof

- Create only approved roots, mode `0700`, no symlinks, no overwrite, durable attempt state before transfer.
- Stream the exact runtime archive under the sealed route; enforce expected bytes and streaming SHA-256; no retry or resume. Safely inspect and extract only the expected archive members within approved staging; reject traversal, links escaping root, device/FIFO/socket, and unexpected inventory. Verify library SHA-256, dependency closure, header identities, global CPU symbol and provider policy. Preserve runtime verification evidence.
- Transfer candidate's eight files serially under sealed route classes. Verify exact sizes, all local SHA-256, available upstream identities, canonical template bytes, JSON parse without rewriting, exact inventory and no unsafe filesystem objects.
- Inspect verified-unsealed candidate graph without session creation: IR/opset, inputs/outputs, shapes/dtypes, external-data linkage and confinement, quantization, KV cache, logits, dynamic dimensions, custom domains/operators and CPU provider plausibility. Reject path escape and unresolved operators/providers.
- **Only after inspection passes**, launch a hardened no-network, bounded-resource child with read-only candidate and verified-runtime mounts. Resolve the exact global CPU symbol and invoke the pinned ABI for `CPUExecutionProvider` only. Validate status ownership/release, provider list, session creation, telemetry and cleanup. Mechanically prevent `Run` and any equivalent inference entrypoint. No plugins, custom-op libraries, GPU provider, historical candidate mounts or writable historical roots.
- Seal runtime and candidate evidence only after all byte, dependency, graph, provider, cleanup and no-Run checks pass. Promote using same-filesystem atomic `renameat2(RENAME_NOREPLACE)` or the repository's proven equivalent; no copy fallback, no existing destination overwrite. Promoted roots read-only. File presence alone never proves success.
- On first failure: stop, consume attempt, preserve failure evidence, perform only attempt-scoped authorized cleanup, and report actual disposition. No new attempt is authorized.

## 6. Frozen product authority

Regardless of acquisition outcome:

```text
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

Track 12N **never** authorizes tokenization, prompt rendering for inference, `Run`, generation, memory qualification, six-run screening, scoring, selection, PatchPilot integration, release or deployment. Verified promotion is artifact readiness, not model suitability.

## 7. Ordered tasks and operator checkpoints

1. **Baseline:** read repository governance, Tracks 12L/12M and relevant acquisition authorities; prove synchronized ancestry, historical seals, zero active attempt and unchanged dependencies.
2. **Plan and preflight:** implement/reuse corrected-ABI plan and preflight validation; revalidate metadata/routes, historical manifests, storage and proposed roots; create no roots.
3. **Checkpoint and STOP:** seal plan/checkpoint, issue a fresh unconsumed attempt ID, update execution record and return for Principal Architect review. No Phase B work.
4. **Approval validation:** only after Rudolf's explicit single-use approval, recheck every binding and create approved roots.
5. **Acquisition:** stream and verify runtime and candidate, enforcing all size/digest/inventory/route limits.
6. **No-Run qualification:** graph inspection, corrected CPU ABI registration, no-Run session proof, seal and atomic promotion, or fail closed.
7. **Closeout and verification:** immutable attempt closeout, complete frozen quality gates, fresh independent verifier, no historical mutation.
8. **Handoff:** report exact result and evidence to Copilot, stop before outcome commit.

**Stop conditions:** identity or ABI drift, missing metadata, route mismatch, inadequate storage, unsafe roots, historical manifest drift, absent/mismatched approval, byte/digest mismatch, unsafe extraction, unsupported graph/provider, unexpected library, any `Run`, isolation/cleanup/seal/promotion failure, or scope expansion. No bypasses.

## 8. Verification and acceptance

Use repository conventions and existing reusable schemas/validators. Add only necessary new records and focused tests; avoid micro-schema proliferation.

Required: `uv sync --frozen`; Ruff format/lint; strict mypy; complete pytest; Track 12L and 12M review validation; Track 12N plan/preflight/approval and closeout validators; all merged validators; synthetic negative tests for approval, route, size, digest, extraction, ABI, provider, `Run`, cleanup and no-replace promotion; corpus/baseline/fixture/comparison/calibration; workflow/dependency policies; docs/links; prohibited-payload scan; `git diff --check`; clean scoped diff and independent verifier.

Success requires exact runtime and candidate identities, no-Run CPU session proof, complete seals, atomic promotion and no prohibited action. If blocked, a valid fail-closed closeout is an acceptable Session outcome, but must not be reported as acquisition success.

## 9. Handoff and review

Return: branch/ancestry, plan/checkpoint/approval binding, attempt ID and state transitions, runtime/candidate local digests, graph inspection, ABI/provider and no-Run proof, seals/promotion or failure/cleanup, files changed, deviations, tests, independent verification, frozen authority and proposed outcome commit.

Final disposition exactly one:

- `candidate-and-runtime-verified-and-promoted`
- `operator-approval-withheld`
- `preflight-failed-before-approval`
- `runtime-acquisition-failed`
- `candidate-acquisition-failed`
- `graph-inspection-failed`
- `load-proof-failed`
- `promotion-withheld`
- `acquisition-stopped-with-evidence`
- `blocked-by-unresolved-authority`

At pre-approval stop, end exactly:

`INTELLIGENCE TRACK 12N AWAITS OPERATOR APPROVAL`

At final handoff, end exactly one:

`INTELLIGENCE TRACK 12N READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

`INTELLIGENCE TRACK 12N BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`

**Review workflow:** implementation in one Cursor Agent chat; Copilot Principal Architect checkpoint review; Rudolf's explicit operator approval; approved acquisition in that same implementation chat; Copilot implementation review; **fresh separate Cursor review-remediation chat**; final independent verification; Copilot outcome-commit authorization; protected PR and main sync controlled by Rudolf.
