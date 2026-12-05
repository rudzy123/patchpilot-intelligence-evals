# Intelligence Track 12D Execution Record

## Record Status

- **Session:** Intelligence Track 12D
- **Specification:** `docs/specs/intelligence-track-12d.md`
- **Branch:** `feat/intelligence-track-12d-acquisition-plan`
- **Status:** `passed`
- **Final verdict:** `ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- **Principal Architect review:** `accepted`
- **Canonical review digest:** `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199`

Allowed states: `pending`, `passed`, `failed`, `blocked`, `withheld`, `not-applicable`, `superseded`.

## 1. Baseline and Authority Commit

| Evidence | Expected | Observed | Status |
|---|---|---|---|
| Repository root | `patchpilot-intelligence-evals` | `patchpilot-intelligence-evals` | passed |
| Main synchronized before branch | true | `HEAD^` equals `origin/main` | passed |
| Authority commit parent equals origin/main | true | `77211aad415a01eae36bceb03199f465a59a6157^` is `761d2c4f89fda158a6e36b7d38f6b763809647e8` | passed |
| Track 12C merged | true | parent subject is the Track 12C merge on `origin/main` | passed |
| Working tree clean after authority commit | true | implementation is uncommitted on top of the authority commit | passed |
| Track 12C review validator | passed | verdict `PATCHPILOT RENDERING PROTOCOL ADOPTED`, exit 0 | passed |
| Protocol digest | `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd` | bound in the sealed plan and asserted by plan generation | passed |
| Dependency/lockfile baseline | unchanged | `git diff --numstat -- pyproject.toml uv.lock` empty, exit 0 | passed |

### Commands

```bash
git status --short --branch
git rev-parse HEAD
git rev-parse HEAD^
git rev-parse origin/main
git log -1 --format='%H %s'
git diff --numstat -- pyproject.toml uv.lock
uv run patchpilot-evals track12c-implementation-review-validation
```

Observed on 2026-12-04:

- `HEAD` `77211aad415a01eae36bceb03199f465a59a6157` `docs(spec): define Intelligence Track 12D`
- `HEAD^` and `origin/main` `761d2c4f89fda158a6e36b7d38f6b763809647e8`
- Track 12C validator: `{"status":"ok","verdict":"PATCHPILOT RENDERING PROTOCOL ADOPTED","selectionOutcome":"no-selection","calibrationStatus":"not-approved","comparisonWinner":null,"productionReady":false,"acquisitionAuthorized":false,"payloadTransferAuthorized":false}`

### Baseline Notes

The authority commit is the specification commit. Its parent is `origin/main`. `pyproject.toml` and `uv.lock` have an empty diff. The working tree at verification contained the uncommitted Track 12D implementation and did not contain a transferred payload or an external acquisition root.

## 2. Bound Identities

| Identity | Required | Observed | Status |
|---|---|---|---|
| Repository | `HuggingFaceTB/SmolLM3-3B-ONNX` | `HuggingFaceTB/SmolLM3-3B-ONNX` | passed |
| Revision | `583cadea149c60c0a737786f61ace5775e165d99` | `583cadea149c60c0a737786f61ace5775e165d99` | passed |
| Precision/format | `q4 / onnx` | `q4 / onnx` | passed |
| Rendering protocol | `patchpilot-rendering-protocol-1.0.0` | `patchpilot-rendering-protocol-1.0.0` | passed |
| Rendering protocol digest | `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd` | `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd` | passed |
| Response governance | `response-contract-governance-1.0.0` | `response-contract-governance-1.0.0` | passed |

Canonical template SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`. Renderer source SHA-256 `a4c9d4eabab4a06558d512b5f2959be80f2c06e2f98f8a360b562f8787e90237`. Jinja subset identity `6270a4391164bc456390701ebf460db0da2929ce928781b58998cde84534901f`. Clock `2026-01-01T00:00:00Z`, UTC, locale `C`, format `%d %B %Y`, output `01 January 2026`. Reasoning mode `/no_think`. Pass rule `six-of-six-schema-valid`. One attributed schema failure is `mandatory-failure`.

## 3. Implementation Phases

| Phase | Specification task | Result | Evidence | Status |
|---|---|---|---|---|
| Baseline verification | Task 1 | authority ancestry and Track 12C validator passed | section 1 | passed |
| Closed plan | Task 2 | plan sealed at `awaiting-operator-approval` | section 5 | passed |
| Transfer/quarantine contracts | Task 3 | policy sealed; transfer function refuses | sections 6 and 7 | passed |
| Verification/inspection | Task 4 | inventory, inspection, and confinement contracts sealed | section 9 | passed |
| Load proof/seal/promotion | Task 5 | load proof refuses execution; promotion refuses copy fallback | sections 9 and 10 | passed |
| Recovery/cleanup/checkpoint | Task 6 | checkpoint sealed with approval `not-issued` | sections 10 and 11 | passed |
| Verification/independent review | Task 7 | verification gate passed; independent result `pass` | sections 14 and 16 | passed |
| Principal Architect handoff | Task 8 | this record, before commit and before operator approval | sections 17 through 19 | passed |

## 4. Exact Inventory

| Path | Expected bytes | Expected upstream SHA-256 | Local SHA-256 required | Status |
|---|---:|---|---|---|
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` | yes | passed |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` | yes | passed |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` | yes | passed |
| `tokenizer_config.json` | 56,919 | unavailable | yes | passed |
| `chat_template.jinja` | 5,575 | canonical template digest | yes | passed |
| `config.json` | 2,056 | unavailable | yes | passed |
| `special_tokens_map.json` | 289 | unavailable | yes | passed |
| `generation_config.json` | 182 | unavailable | yes | passed |

- **Expected file count:** 8
- **Expected logical bytes:** `2,854,440,223`
- **Observed plan total:** `2,854,440,223`
- **Inventory validation:** passed. The sealed plan contains these eight files and this sum. `chat_template.jinja` local SHA-256 must equal `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`. License evidence is the Track 12A Apache-2.0 review (`licenseName` `Apache-2.0`, `licenseOutcome` `compatible`, `noticeFile` `absent-from-required-inventory`, `evidenceRecord` `track12a-pinned-license-review`). LICENSE and NOTICE are not transferred files.

## 5. Acquisition Plan

- Plan schema/version: `smollm3-acquisition-plan` / `1.0.0`
- Plan status: `awaiting-operator-approval`
- Plan digest: `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`
- Digest reproducible: yes. Independent recomputation with canonical JSON, excluding `planDigest`, matched the field.
- Material-change sensitivity: covered by `tests/test_smollm3_acquisition_plan.py` in the 1,075-test run
- Local/host/time/secret data excluded: yes. The digest input is the sealed constant document. `reject_sensitive` rejects `?`, `/home/`, `/Users/`, `/var/`, `AKIA`, `PRIVATE KEY`, `ghp_`, `hf_`, `X-Amz`, `Signature=`, and `token=`.
- Acquisition plan created: `true`
- Operator approval: `not-issued`
- Payload transfer authorized: `false`
- Disposition: `acquisition-plan-sealed-awaiting-operator-approval`
- Record: `candidates/authorization/smollm3-acquisition-plan.json`

## 6. Network and Transfer Policy

| Field | Planned value | Validated | Status |
|---|---|---|---|
| Initial host | `huggingface.co` | sealed and tested | passed |
| Delivery host class | `us.aws.cdn.hf.co`; preflight `not-observed`; host difference stops before the body | sealed and tested | passed |
| Scheme | HTTPS only | sealed and tested | passed |
| Redirect limit | 1 | sealed; Track 8A value 2 is recorded and not adopted | passed |
| Authentication/cookies | prohibited | sealed and tested | passed |
| Signed URL persistence | prohibited; stored redirect drops query and fragment | sealed and tested | passed |
| Serial transfers | required | sealed | passed |
| Automatic retries | 0 | sealed; Track 8A retry limit 2 is recorded and not adopted | passed |
| Connect timeout | 30 seconds | Track 8A `connectTimeoutSeconds` | passed |
| Header timeout | 120 seconds | binding `track8a-stall-timeout-bounds-header-receipt` | passed |
| Idle timeout | 120 seconds | binding `track8a-stall-timeout-bounds-idle-reads` | passed |
| Whole-transfer timeout | 2,700 seconds | binding `track8a-candidate-file-limit` | passed |
| Per-file hard limits | exact expected size | sealed | passed |
| Aggregate hard limit | `2,854,440,223` | sealed | passed |
| Resume | prohibited | sealed | passed |
| Overwrite | prohibited | `O_CREAT|O_EXCL|O_NOFOLLOW|O_WRONLY` | passed |

Canonical URL identity: `https://huggingface.co/HuggingFaceTB/SmolLM3-3B-ONNX/resolve/583cadea149c60c0a737786f61ace5775e165d99/{path}`. `transfer_payload` raises `transfer-not-authorized`.

## 7. Storage and Root Policy

| Field | Required | Observed plan | Status |
|---|---:|---:|---|
| Required logical bytes | `2,854,440,223` | `2,854,440,223` | passed |
| Quarantine peak | `2,855,656,735` | `2,855,656,735` | passed |
| Verified steady state | `2,855,591,199` | `2,855,591,199` | passed |
| Free-space floor | `7,614,409,548` | `7,614,409,548` | passed |
| Copy transition peak | `10,468,849,771` | `10,468,849,771` | passed |
| Copy fallback | prohibited | prohibited | passed |
| Same filesystem | mandatory | true | passed |
| Actual free space | pending until operator checkpoint | `actualFreeBytes` null; status `pending` | passed |
| External root created | false | false | passed |

Plan generation asserts these peaks against `storage_terms()`. `create_external_root` raises `root-not-authorized`. `delete_historical_artifact` raises `historical-deletion-prohibited`. The committed checkpoint roots are abstract classes `model-quarantine`, `model-verified`, and `result`, each with `created` false and `pathCommitted` false.

## 8. State Machine and Stop Rules

- States defined: `planned`, `awaiting-operator-approval`, `approved`, `transferring`, `transferred`, `verifying`, `verified-unsealed`, `inspecting`, `load-proof-pending`, `load-proof-passed`, `sealed`, `promotion-ready`, `promoted`
- Failure states defined: `approval-withheld`, `preflight-failed`, `transfer-rejected`, `size-mismatch`, `upstream-identity-mismatch`, `local-digest-mismatch`, `inventory-mismatch`, `external-data-escape`, `inspection-failed`, `custom-operator-unresolved`, `provider-unresolved`, `load-proof-failed`, `seal-failed`, `promotion-failed`, `cleanup-required`
- Monotonic transitions validated: forward edges only; failure states are terminal. Covered by `tests/test_acquisition_attempt_state.py`.
- Consumed-attempt reuse prohibited: attempt ID is SHA-256 of `planDigest`, a colon, and fresh entropy. Entropy is `[A-Za-z0-9]{32,128}`. The plan digest does not include entropy.
- Partial-file rejection: tested
- Ambiguous recovery requires review: `recover` does not continue and does not promote
- Stop-condition coverage: the fourteen specification stop conditions were checked. None fired. The independent reviewer recorded the same result.

The committed attempt template stays `currentState` `not-issued`, `attemptId` `not-issued`, and an empty evidence log.

## 9. Verification, Inspection, and Seal Contracts

### Inventory Verification

- Exact path/size closure: sealed and tested
- Local SHA-256 all files: required for every file
- Upstream digest checks: required for the three files with published hashes; unavailable upstream hashes stay local-mandatory
- Unexpected-file rejection: tested
- Link/device/path-escape rejection: symlink, FIFO, socket, device, and hardlink cases tested

The committed inventory template status is `not-transferred` and `observedFileCount` is 0.

### No-Run Graph Inspection

- Contract defined: required evidence is parse success, IR and opset, input and output names, shapes, ranks, dtypes, initializers, external data, quantization operators, KV cache, logits, dynamic dimensions, provider requirements, and completeness
- External-data confinement: absolute paths, empty segments, colons, `..`, and any name other than the two sealed location strings are `external-data-escape`
- Graph interface evidence required: yes, before session creation and before promotion
- Custom domains/operators block: a non-empty custom-domain or custom-operator list, or `customOperatorsResolved` false, yields `custom-operator-unresolved`
- Provider uncertainty block: the provider list must be exactly `CPUExecutionProvider` with `providerResolved` true

The committed inspection template status is `not-performed` and decision `not-run`. This Session does not parse the ONNX graph.

### No-Run Load Proof

- Runtime: `ONNX Runtime v1.31.1`
- Provider: `CPUExecutionProvider`
- Session creation only: policy `only-after-inspection-pass`; template `executed` false
- `Run` mechanically prohibited: `authorize_operation` rejects `Run`, `run`, and `session.run`; `execute_load_proof` raises `not-authorized`
- Network denied: `bubblewrap-network-namespace`; `seccompClaimed` false
- Dependency closure: exact
- Cleanup/telemetry: required by the sealed policy; not performed in this Session
- Limits: address space and `MemoryMax` `12884901888`, `tasksMax` 32, CPU 600 seconds, wall clock 900 seconds, stdout 8192, stderr 262144, child file size 67108864, open files 256, profile `linux-bwrap-systemd-v1` `1.0.0`
- `pinnedRuntimeVersionVerified`: false
- `runtimeCompatibility`: `plausible-requires-load-proof`
- Context memory: `insufficient-evidence`

### Verification Seal

- Seal completeness rule: inventory closure, local SHA-256, upstream matches, license and notice evidence, canonical template match, graph inspection, external-data confinement, no-Run load proof, cleanup, and an immutable evidence write
- Plan/attempt/files/inspection/load-proof/protocol binding: seal policy binds plan digest, attempt ID, authority state, file digests, graph-inspection digest, load-proof digest, and protocol digest
- Seal digest reproducibility: synthetic in-memory seal tests passed. The committed template `sealStatus` and `sealDigest` stay `not-issued`.

## 10. Promotion, Recovery, and Cleanup

- Same-filesystem atomic no-replace rename: `renameat2` with `RENAME_NOREPLACE`, then mode `0o500` and parent fsync
- Copy fallback rejected: `copy_fallback` raises `copy-fallback-prohibited`; a cross-device rename does not copy
- Existing destination refusal: tested
- Crash recovery per state: every active state has a recovery row; recovery never promotes
- Attempt-scoped cleanup: deletes only files inside an attempt root that is mode `0700`, not a symlink, outside the repository, and disjoint from preserved historical paths
- Historical artifact deletion prohibited: tested and enforced by `delete_historical_artifact`
- Cleanup performed in Track 12D: `false`
- Promotion performed in Track 12D: `false`

## 11. Operator Checkpoint

- Checkpoint record path: `candidates/authorization/acquisition-operator-checkpoint.json`
- Checkpoint status: `awaiting-approval`
- Checkpoint digest: `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`
- Plan digest included: `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`
- Inventory included: the eight-file `files` array from the plan
- Network policy included: yes
- Limits/timeouts included: `transferPolicy` and `freeSpaceFloorBytes`
- Free-space evidence: `actualFreeBytes` null, `actualFreeSpaceStatus` `pending`
- Graph/load-proof boundaries included: `graphInspectionPolicy` and `loadProofPolicy`
- Recovery/cleanup included: `recoveryPolicy` and `cleanupPolicy`
- Seal and promotion rules included: `sealPolicy` and `promotionPolicy`
- Zero-byte transfer confirmation: `payloadBytesTransferred` 0, `zeroByteTransfer` true, `transferBegun` false
- Operator approval: `not-issued`
- Transfer begun: `false`
- External root created: `false`

## 12. Build Notes and Deviations

### Build Notes

Timeouts are the Track 8A controlled-acquisition values: connect 30 seconds, stall 120 seconds, and candidate whole-file 2,700 seconds. Header receipt and idle body reads both use that 120-second stall bound because Track 8A does not define a separate header timeout. Track 12D uses zero automatic retries and one redirect. Track 8A's retry limit 2 and maximum redirects 2 are recorded on the plan with `track8aAutomaticRetryAdopted` false and `track8aMaxRedirectsAdopted` false. Plan generation raises `timeout-authority` if those Track 8A constants differ.

Load-proof ceilings are the hardened load-proof limits and the 12 GiB memory cap. The synthetic 256 MiB fixture profile is not the candidate ceiling.

No acquire or execute command was added. Schemas are const-locked to the sealed documents. `pyproject.toml` and `uv.lock` are unchanged.

The Principal Architect acceptance records one terminology clarification. During graph inspection and no-Run load proof the candidate is a verified-unsealed quarantine candidate. The order remains transfer, byte verification, verified-unsealed quarantine state, graph inspection, no-Run load proof, verification seal, promotion-ready, and atomic promotion. The clarification does not change the plan digest or the checkpoint digest.

### Deviations

| ID | Spec task | Observed condition | Authority impact | Scope impact | Decision | Approval | Resolution |
|---|---|---|---|---|---|---|---|
| none | n/a | no required change to scope, authority, transfer policy, security boundaries, protocol identity, acceptance criteria, or the specification | none | none | no deviation recorded | not required | n/a |

Independent review notes in section 16 are recorded for Principal Architect review. They did not trigger a specification stop condition and they are not recorded as deviations.

## 13. Files Changed

| Path | Purpose | Allowed surface | Notes |
|---|---|---|---|
| `.github/workflows/validate.yml` | Repository Contracts step for the nine Track 12D validators and `track12d-implementation-review-validation` | yes | after Track 12C and before workflow policy; no execute command |
| `README.md` | documents the nine validators and the implementation-review validator | yes | same order as the workflow |
| `src/patchpilot_intelligence_evals/cli.py` | registers the nine validators | yes | no execute command |
| `src/patchpilot_intelligence_evals/schemas.py` | registers the nine schema names and `track12d-implementation-review` | yes | |
| `src/patchpilot_intelligence_evals/smollm3_acquisition_plan.py` | plan generation, digest, transfer refusal | yes | new |
| `src/patchpilot_intelligence_evals/acquisition_operator_checkpoint.py` | checkpoint generation | yes | new |
| `src/patchpilot_intelligence_evals/acquisition_attempt_state.py` | state machine and attempt identity | yes | new |
| `src/patchpilot_intelligence_evals/quarantined_inventory.py` | inventory judgment | yes | new |
| `src/patchpilot_intelligence_evals/no_run_graph_inspection.py` | no-Run inspection contract | yes | new |
| `src/patchpilot_intelligence_evals/no_run_load_proof.py` | no-Run load-proof contract | yes | new |
| `src/patchpilot_intelligence_evals/candidate_verification_seal.py` | seal contract | yes | new |
| `src/patchpilot_intelligence_evals/acquisition_promotion.py` | no-replace promotion contract | yes | new |
| `src/patchpilot_intelligence_evals/acquisition_cleanup.py` | attempt-scoped cleanup contract | yes | new |
| `src/patchpilot_intelligence_evals/track12d_review_cli.py` | nine validator handlers and `track12d-implementation-review-validation` | yes | new |
| `schemas/smollm3-acquisition-plan.schema.json` | closed plan schema | yes | new |
| `schemas/acquisition-operator-checkpoint.schema.json` | closed checkpoint schema | yes | new |
| `schemas/acquisition-attempt-state.schema.json` | closed attempt-state schema | yes | new |
| `schemas/quarantined-inventory.schema.json` | closed inventory schema | yes | new |
| `schemas/no-run-graph-inspection.schema.json` | closed inspection schema | yes | new |
| `schemas/no-run-load-proof.schema.json` | closed load-proof schema | yes | new |
| `schemas/candidate-verification-seal.schema.json` | closed seal schema | yes | new |
| `schemas/acquisition-promotion.schema.json` | closed promotion schema | yes | new |
| `schemas/acquisition-cleanup.schema.json` | closed cleanup schema | yes | new |
| `candidates/authorization/smollm3-acquisition-plan.json` | sealed plan | yes | new |
| `candidates/authorization/acquisition-operator-checkpoint.json` | sealed checkpoint | yes | new |
| `candidates/templates/acquisition-attempt-state-template.json` | not-issued attempt template | yes | new |
| `candidates/templates/quarantined-inventory-template.json` | not-transferred inventory template | yes | new |
| `candidates/templates/no-run-graph-inspection-template.json` | not-performed inspection template | yes | new |
| `candidates/templates/no-run-load-proof-template.json` | not-performed load-proof template | yes | new |
| `candidates/templates/candidate-verification-seal-template.json` | not-issued seal template | yes | new |
| `candidates/templates/acquisition-promotion-template.json` | not-performed promotion template | yes | new |
| `candidates/templates/acquisition-cleanup-template.json` | not-performed cleanup template | yes | new |
| `tests/test_smollm3_acquisition_plan.py` | plan, digest, URL, timeout, and refusal tests | yes | new |
| `tests/test_acquisition_operator_checkpoint.py` | checkpoint digest test | yes | new |
| `tests/test_acquisition_attempt_state.py` | transition, reuse, and recovery tests | yes | new |
| `tests/test_quarantined_inventory.py` | closure and file-type tests | yes | new |
| `tests/test_no_run_graph_inspection.py` | confinement and block tests | yes | new |
| `tests/test_no_run_load_proof.py` | Run prohibition tests | yes | new |
| `tests/test_candidate_verification_seal.py` | seal completeness tests | yes | new; `_seal` is annotated `dict[str, Any]` so `mypy src tests` accepts the digest-length check |
| `tests/test_acquisition_promotion.py` | rename and copy-fallback tests | yes | new |
| `tests/test_acquisition_cleanup.py` | containment tests | yes | new |
| `tests/test_repository.py` | README, help, and document order | yes | modified |
| `tests/test_workflows.py` | workflow command order | yes | modified |
| `docs/architecture/smollm3-controlled-acquisition.md` | plan architecture | yes | new |
| `docs/architecture/quarantine-verification-and-sealing.md` | quarantine and seal architecture | yes | new |
| `docs/architecture/no-run-graph-and-load-proof.md` | inspection and load-proof architecture | yes | new |
| `docs/operations/smollm3-acquisition-runbook.md` | operator runbook | yes | new |
| `docs/operations/acquisition-crash-recovery.md` | recovery operations | yes | new |
| `docs/operations/acquisition-attempt-cleanup.md` | cleanup operations | yes | new |
| `docs/provenance/track12d-acquisition-plan.md` | session note | yes | points at the acceptance record; approval stays `not-issued` |
| `docs/provenance/track12d-implementation-review.md` | acceptance narrative | yes | review digest from `review_digest` |
| `candidates/authorization/track12d-implementation-review.json` | sealed acceptance record | yes | digest from `review_digest` |
| `schemas/track12d-implementation-review.schema.json` | closed review schema | yes | const-locked to the sealed record |
| `src/patchpilot_intelligence_evals/track12d_implementation_review.py` | review builder and validator source | yes | no execute command |
| `tests/test_track12d_implementation_review.py` | review digest and authority tests | yes | |
| `AGENTS.md` | Track 12D acceptance bullet | yes | one insertion after the unchanged Track 12C acceptance bullet |
| `docs/execution-records/intelligence-track-12d.md` | this live Session record | yes | Principal Architect review accepted |

The specification, `pyproject.toml`, and `uv.lock` are unchanged. No historical Track 12, 12A, 12B, or 12C path is in `git diff --name-only HEAD`.

## 14. Verification Gate

| Command/check | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages | unrestricted chain, 2026-12-04T20:07:12Z |
| Ruff format | 0 | passed | 450 files already formatted | `uv run ruff format --check src tests` |
| Ruff lint | 0 | passed | All checks passed | `uv run ruff check src tests` |
| strict mypy | 0 | passed | 231 source files | `uv run mypy src/patchpilot_intelligence_evals` |
| complete pytest | 0 | passed | 1,075 passed | progress reporter reached 100% with 1,075 pass marks and no failure marks; elapsed 568.139s; `.pytest_cache` `lastfailed` is empty |
| Track 12C review validation | 0 | passed | `PATCHPILOT RENDERING PROTOCOL ADOPTED` | `track12c-implementation-review-validation` |
| Track 12D validators | 0 | passed | nine commands | plan, checkpoint, attempt state, inventory, inspection, load proof, seal, promotion, cleanup |
| all merged validators | 0 | passed | 213 commands, 0 failures | real-candidate boundary through dependency-architecture policy, including Tracks 12C and 12D |
| corpus/baseline | 0 | passed | corpus digest `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`; 24 cases | both commands exit 0 |
| fixture/comparison/calibration | 0 | passed | comparison `comparable`, winner null; calibration digest `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, approval `not-approved` | empty `build/ci-*` directories, then removed |
| workflow/dependency policy | 0 | passed | both status ok | last two of the 213 commands |
| docs/relative links | 0 | passed | `tests/test_repository.py::test_relative_links_resolve` | exit 0 |
| prohibited-artifact scan | 0 | passed | no `tokenizer.json`, `.onnx`, or `.onnx_data` payload | `find` printed nothing; `git ls-files` payload match none |
| `git diff --check` | 0 | passed | no whitespace errors | unrestricted |
| working-tree inspection | 0 | passed | 51 status lines before this record update | SHA-256 `7b43966d3c9fde0686544acd12888e322dd5f01cf224bc6a3e71af9c95588725` |

### Verification Exceptions

- Sandboxed limitations: the sandbox backend could not apply Landlock or bubblewrap. Sync, lint, mypy, pytest, validators, corpus, fixtures, and git checks used unrestricted execution.
- Authoritative unrestricted reruns: the chain above. Fixture output was written only under gitignored `build/ci-*` and removed after the evidence was recorded. Those directories are not an acquisition cache, quarantine root, verified root, or result root.
- Superseded failures: none in this gate.

### Principal Architect review verification

The table above is the implementation gate and stays as recorded. After the acceptance record was sealed, an unrestricted review gate ran on 2026-12-04. It does not replace those rows.

| Command/check | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages | started `2026-12-04T21:00:49Z` |
| Ruff format | 0 | passed | 679 files already formatted | `uv run ruff format --check .` |
| Ruff lint | 0 | passed | All checks passed | `uv run ruff check .` |
| strict mypy | 0 | passed | 452 source files | `uv run mypy src tests`, the workflow command |
| complete pytest | 0 | passed | 1,076 passed in 632.09s | includes the review tests and `tests/test_repository.py::test_relative_links_resolve` |
| nine Track 12D validators | 0 | passed | nine `status` `ok` | plan digest echoed `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`; `operatorApproval` `not-issued` |
| `track12d-implementation-review-validation` | 0 | passed | verdict `ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL` | review digest `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199` |
| `track12c-implementation-review-validation` | 0 | passed | verdict `PATCHPILOT RENDERING PROTOCOL ADOPTED` | inside the Track 12C repository-contract step |
| all merged validators | 0 | passed | 214 commands, 0 failures | real-candidate boundary through dependency-architecture policy; 32 repository-contract steps exited 0 |
| corpus/baseline | 0 | passed | corpus digest `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`; 24 cases | both commands exit 0 |
| fixture/comparison/calibration | 0 | passed | comparison `comparable`, winner null; calibration digest `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, approval `not-approved` | empty `build/ci-*` directories, then removed |
| workflow/dependency policy | 0 | passed | workflow `status` `ok`, 5 action pins, 3 workflows, ruleset `not-applied`; dependency `packageCount` 19, `deniedCount` 0 | both commands exit 0 |
| docs/relative links | 0 | passed | covered by the 1,076-test pytest run | `test_relative_links_resolve` |
| prohibited-artifact scan | 0 | passed | no `tokenizer.json`, `.onnx`, or `.onnx_data` payload | `find` printed nothing; `git ls-files` payload match none |
| `git diff --check` | 0 | passed | no whitespace errors | unrestricted |
| `pyproject.toml` and `uv.lock` | 0 | unchanged | empty `git diff --name-only` | |
| plan digest | 0 | unchanged | `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` | |
| checkpoint digest | 0 | unchanged | `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240` | |
| operator approval | 0 | `not-issued` | plan, checkpoint, and review record | |
| payload / external root / graph / session / `Run` | 0 | false | `payloadBytesTransferred` 0; `externalRootCreated`, `graphLoaded`, `modelSessionCreated`, and `runInvoked` false | |
| historical artifacts | 0 | unchanged | no Track 12, 12A, 12B, or 12C path in `git diff --name-only HEAD` | |

The implementation gate ran `mypy` on `src/patchpilot_intelligence_evals` and reported 231 files. This review gate ran `mypy src tests` and reported 452 files. The only annotation added for that command is `_seal() -> dict[str, Any]` in `tests/test_candidate_verification_seal.py`. It does not change the plan digest, the checkpoint digest, or review digest `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199`. `boundedCorrections` stays `terminology-clarification-only`.

## 15. Scope and Mutation Proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Payload bytes transferred | 0 | `payloadBytesTransferred` 0; `transfer_payload` raises `transfer-not-authorized`; prohibited-artifact scan empty | passed |
| External root created | false | `externalRootCreated` false; `create_external_root` raises `root-not-authorized` | passed |
| Graph loaded | false | `graphLoaded` false; inspection template `not-performed` | passed |
| Model session created | false | `modelSessionCreated` false; `execute_load_proof` raises `not-authorized` | passed |
| `Run` invoked | false | `runInvoked` false; `authorize_operation` rejects `Run` | passed |
| Dependency/lockfile changed | false | `pyproject.toml` and `uv.lock` diff empty | passed |
| Operator approval issued | false | `operatorApproval` `not-issued` on the plan and checkpoint | passed |
| Historical artifact changed | false | no historical Track 12 through 12C path in the diff against `HEAD` | passed |
| Candidate selected | false | `selectionOutcome` `no-selection`; `weightedScore` null | passed |
| Production authority introduced | false | `productionReady` false; `acquisitionAuthorized` false; `payloadTransferAuthorized` false | passed |

## 16. Independent Verification

- Verifier identity/class: fresh independent read-only reviewer `2f542d45-cd77-4a26-a792-2520c5c619fd`. This verifier did not implement the session.
- Independent from implementation: the verifier was instructed to avoid edits, downloads, graph loads, `Run`, dependency changes, and `build/` writes.
- Snapshot before: branch `feat/intelligence-track-12d-acquisition-plan` at `77211aad415a01eae36bceb03199f465a59a6157`, 51 `git status --short --branch` lines, without this completed execution-record update.
- Snapshot after: the same 51 lines. Status SHA-256 `7b43966d3c9fde0686544acd12888e322dd5f01cf224bc6a3e71af9c95588725`. A later local `git status --short --branch | sha256sum` matched that digest before this record was written.
- Checks: plan and checkpoint digests recomputed with standalone hashing; eight-file inventory and sum; Track 8A timeout binding; refusal functions; absence of an execute command; mechanical `Run` prohibition; frozen authority; closed schemas; state machine; promotion; payload-file scan; `git diff --check`.
- Findings: no blocking findings. Five non-blocking notes:
  1. `judge_inspection` treats any non-empty `customDomains` as `custom-operator-unresolved`, including when `customOperatorsResolved` is true. The plan does not decide whether `com.microsoft` is a custom domain. This fails closed.
  2. `reject_sensitive` does not list every host-path prefix. The sealed documents are constant records and contain none of the unlisted prefixes.
  3. The checkpoint copies recovery, transfer, inspection, load-proof, seal, promotion, and cleanup policy, and binds `successStates`, `failureStates`, and `transitions` through `planDigest`. Those three arrays are not repeated as checkpoint fields.
  4. The synthetic seal binds candidate identity through `planDigest`. `promote_no_replace` takes no seal argument. The seal-before-promotion order is the state machine. Neither function is a CLI command in this Session.
  5. `allowedExternalLocations` lists `model_q4.onnx_data` and `onnx/model_q4.onnx_data`. Any other location is an escape.
- Result: `pass`

### Review-remediation independent verification

- Verifier identity: fresh read-only reviewer `4d78cc85-57e9-4aa4-9a2a-6e39ae44b678`. This verifier did not implement Track 12D and did not write the review-remediation.
- Fingerprints before verification, recomputed at the end with the same three hashes:
  - `git status --short --branch` SHA-256 `4182f0147df0e4526913653885e5cd1c143d2515aef9b637162d3622cac3d78a`
  - `git diff HEAD` SHA-256 `39b08385d725b20a80ec35c5c47bb3bf2b39c301757b07141a876f68804bd4de`
  - untracked inventory SHA-256 `a20d42f18882b1bf9fdf1813bc3d06e6c0b99c18c19dfe7ef56e0b20293c83be`
- Recomputed plan digest `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`.
- Recomputed checkpoint digest `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`.
- Recomputed review digest `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199` through `review_digest`.
- Confirmed the eight-file inventory and aggregate `2,854,440,223`, transfer policy and limits, free-space policy, state-machine closure, verified-unsealed quarantine terminology, external-data confinement, mechanical `Run` prohibition, seal-before-promotion, cleanup containment, and the frozen authority.
- Project files were unchanged during verification. This subsection was written after those fingerprints matched.
- Blocking findings: none.
- Result: `pass`

## 17. Principal Architect Review

- Review date: `2026-12-04`
- Review authority: PatchPilot Principal Systems Architect
- Review status: `accepted-by-principal-systems-architect`
- Verdict: `ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- Corrections: terminology clarification only. The sealed plan bytes and checkpoint bytes are unchanged.
- Canonical review digest: `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199`
- Review evidence: acceptance record [track12d-implementation-review.json](../../candidates/authorization/track12d-implementation-review.json), produced by `review_digest`. The narrative is [track12d-implementation-review.md](../provenance/track12d-implementation-review.md).
- Operator approval: `not-issued`
- Actual free bytes: pending
- Actual filesystem identity: pending
- Payload bytes transferred: 0
- External root created: false

### Terminology clarification

During graph inspection and no-Run load proof the candidate is a verified-unsealed quarantine candidate. The preserved order is transfer, byte verification, verified-unsealed quarantine state, graph inspection, no-Run load proof, verification seal, promotion-ready, and atomic promotion. This clarification does not change plan digest `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` or checkpoint digest `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`.

The five independent-review notes in section 16 are accepted:

1. Nonempty custom domains fail closed.
2. `reject_sensitive` is a bounded marker-list check over constant committed records and is not represented as a general secret scanner.
3. Transition arrays are bound through the plan digest.
4. Seal-before-promotion is enforced by the state machine.
5. The external-data allowlist contains exactly `model_q4.onnx_data` and `onnx/model_q4.onnx_data`.

`track12d-implementation-review-validation` is registered after the nine Track 12D validators in the CLI, README, and Repository Contracts workflow. It reads the acceptance record and does not call Run.

## 18. Final Authority State

```text
acquisitionPlanDisposition: acquisition-plan-sealed-awaiting-operator-approval
acquisitionPlanCreated: true
planStatus: awaiting-operator-approval
planDigest: 908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0
operatorApproval: not-issued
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

`installationAuthorized` remains false on the existing Track 8A record. This Session does not set it.

## 19. Proposed Outcome Commit and PR

- Proposed commit: `feat(evals): seal SmolLM3 q4 acquisition plan`
- Proposed PR title: `Seal SmolLM3 q4 acquisition plan`
- PR summary: Seal the immutable SmolLM3 q4 acquisition plan and operator checkpoint. The plan digest is `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`. The checkpoint digest is `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`. Approval stays `not-issued`. No payload is transferred and no root is created.
- Required checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review

The outcome commit uses the message above. The pull request targets `main` so the protected checks run. Post-merge verification stays pending until a separately authorized merge.

## 20. Post-Merge Verification

Complete only after separately authorized merge.

- Merged PR: `pending`
- Merged SHA: `pending`
- Local main equals origin/main: `pending`
- Validation on merged SHA: `pending`
- CodeQL on merged SHA: `pending`
- Final state: `pending`
