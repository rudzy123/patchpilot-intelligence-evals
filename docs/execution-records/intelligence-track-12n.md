# Intelligence Track 12N Execution Record

- **Specification:** `docs/specs/intelligence-track-12n.md`
- **Branch:** `feat/intelligence-track-12n-corrected-abi-acquisition`
- **Phase:** `candidate-acquisition-failed`
- **Status:** `failed`
- **Principal Architect checkpoint review:** `approved`
- **Checkpoint review verdict:** `APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION`
- **Principal Architect review:** `accepted`
- **Review date:** 2026-12-18
- **Review authority:** PatchPilot Principal Systems Architect
- **Verdict:** `CANDIDATE ACQUISITION FAILED`
- **Failure code:** `inventory-mismatch`
- **Final disposition:** `candidate-acquisition-failed`
- **Review digest:** `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`

Allowed evidence states: `pending`, `passed`, `failed`, `blocked`, `withheld`, `not-applicable`, `superseded`. Never prepopulate a successful observation.

Tasks 1 through 3 sealed the plan and one unconsumed attempt. On 2026-12-18 the Principal Architect checkpoint review was recorded as `approved`, verdict `APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION`, and Rudolf Musika's operator approval matched that binding. The attempt then ran and stopped with disposition `candidate-acquisition-failed`, failure code `inventory-mismatch`, and state `transfer-rejected`. The attempt is consumed and is not resumable. No graph was loaded, no session was created, and `Run` was not invoked. On 2026-12-18 the Principal Architect accepted that failure. The review digest is `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`, produced by `review_digest`. The acceptance does not modify the inventory comparator, bypass the failed check, or resume the attempt.

## 1. Baseline and ancestry

| Evidence | Required | Observed | State |
|---|---|---|---|
| Authority commit parent = origin/main | true | `HEAD` `089073fcfce0179f91db9ea833f22a457f2b414c` (`docs(spec): define Intelligence Track 12N`); `HEAD^` and `origin/main` both `bd0e6067892e3ca8eef8cbae23343c4a2de18b2c` | passed |
| Track 12M merged review | valid | parent is `Merge pull request #35 from rudzy123/feat/intelligence-track-12m-cpu-provider-abi`; review validator status `ok`; verdict `CPU PROVIDER ABI CONTRACT CORRECTED`; review digest `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412` | passed |
| Track 12M ABI digest | `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66` | `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66` | passed |
| Track 12K source digest | `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8` | `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8` | passed |
| Candidate inventory digest | `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f` | `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f` | passed |
| Rendering protocol digest | `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd` | `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd` | passed |
| Track 12L attempt consumed and untouched | true | attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` stays `transfer-rejected` and consumed; review digest `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2`; quarantine `empty`; those historical files are absent from the working-tree diff | passed |
| Dependencies/lockfile unchanged | true | `pyproject.toml` and `uv.lock` have no diff and match `HEAD` | passed |

The Track 12M contract field `newAcquisitionPlanCreated` stays false. Its `reviewStatus` stays `pending-principal-architect-review`. `providerBindingDynamicallyVerified` stays false. `runtimeSourceAuthoritySealed` stays true. This Session adds a separate plan. It does not rewrite the Track 12M record.

Evidence-set digest recomputed with the source authority: `0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d`.

## 2. Replacement plan

- Plan schema/version: `corrected-abi-acquisition-plan` / `1.0.0`
- Plan digest: `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`
- Disposition: `corrected-abi-acquisition-plan-sealed-awaiting-operator-approval`
- Corrected ABI bound: contract `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`; mechanism `global-c-export`; symbol `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`; signature `OrtStatus* (OrtSessionOptions*, int)`; System V AMD64; `use_arena` 1; OrtApi CPU member absent
- Runtime identity bound: commit `6af1a932e2286d5c58166085d24c68783033edee`, release `424667771`, asset `679207935`, archive `onnxruntime-linux-x64-1.31.1.tgz`, 11,413,655 bytes, SHA-256 `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Library: `libonnxruntime.so.1.31.1`, SHA-256 `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Provider: `CPUExecutionProvider`
- Candidate identity bound: `HuggingFaceTB/SmolLM3-3B-ONNX` revision `583cadea149c60c0a737786f61ace5775e165d99`, precision `q4`, format `onnx`, 8 files, logical bytes 2,854,440,223
- Routes, timeouts, limits, storage and root policy: bound; floor 7,614,409,548, fresh runtime staging 41,098,300, reserve 65,536, required 7,655,573,384; committed `actualFreeSpaceStatus` stays `pending`
- Graph/no-Run/seal/promotion/cleanup contract: bound; `run` `mechanically-prohibited`; `seccompClaimed` false; promotion unauthorized until a later approved phase; copy fallback prohibited
- Machine-specific values excluded from digest: true
- Canonical preflight identity digest: `e28fad238542ab0204b7faac0db44b64235f5a492170f4cd7662d90c95886500`
- Committed plan `attemptId`: `not-issued`
- Committed plan `operatorApproval`: `not-issued`
- Committed plan status: `awaiting-operator-approval`. The live attempt state is separate and is `transfer-rejected`

`payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `dynamicVerificationPerformed` stays false. The historical Track 12L plan digest `a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e` stays unmodified and is not the plan for this attempt.

## 3. Pre-approval runtime and candidate route evidence

Command: `corrected-abi-host-preflight` with parent `/var/tmp`, runtime cache `/var/tmp/patchpilot-evals-track8a/runtime-cache`, and model cache `/var/tmp/patchpilot-evals-track8a/model-cache`. Metadata method `GET` with `Accept: application/vnd.github+json` and `X-GitHub-Api-Version: 2026-03-10`. Route method `HEAD` with `Accept: */*`. Accepted binary body bytes: `0`. `octetStreamAcceptSent` stays false. No redirect was followed for the JSON endpoints. Response bodies were not retained.

### Runtime source

- Tag ref/type/commit: `refs/tags/v1.31.1`, lightweight `commit`, `6af1a932e2286d5c58166085d24c68783033edee`
- Terminal type/SHA: `commit`, `6af1a932e2286d5c58166085d24c68783033edee`
- Commit tree and parent comparison: `treeSha` match and `parentShas` match
- Release ID/tag/state: `424667771`, tag `v1.31.1`, draft false, prerelease false
- Asset ID/name/state/size/digest: `679207935`, `onnxruntime-linux-x64-1.31.1.tgz`, `uploaded`, 11,413,655, `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Exact asset uniqueness: name count 1, asset ID count 1, release list agrees with the exact asset
- `target_commitish`: `rel-1.31.1`, and `targetCommitishIsTagAuthority` false
- Release immutable: `false`, field present
- Tag-object requests: `0`
- Redirects followed: `0`
- Binary body bytes accepted: `0`
- Revalidation status: `passed`

Every stored comparison field is `match`: `assetId`, `assetName`, `commitSha`, `draft`, `objectSha`, `objectType`, `officialDigest`, `parentShas`, `prerelease`, `ref`, `releaseId`, `size`, `state`, `tagObjectCount`, `targetCommitish`, `targetCommitishIsTagAuthority`, `treeSha`, and `uniqueness`.

Observed response sizes and SHA-256 values, which stay outside canonical identity:

| Endpoint | Requested | Status | Bytes | SHA-256 |
|---|---|---:|---:|---|
| git-ref | true | 200 | 353 | `30dc3a2935a870df8635b628a7cbdf3f9f06a49b14ebb33c7d701545985a2d87` |
| git-tag | false | not requested | 0 | `not-requested` |
| git-commit | true | 200 | 5,190 | `a15bac11b39bd2dfc49bd08f7820898e7da9fd10380aa68b3541a1419fab1a6f` |
| release-by-tag | true | 200 | 18,113 | `d6c58402b09836ae0bc237e82c4829118f3d58afb6413fc30910d7f55257d34d` |
| exact-asset | true | 200 | 1,507 | `2fa80b39f0c1bc027712223462395ef914f87593dd8f16c55102948ca744097c` |

### Runtime routes

| Artifact | Status chain | Terminal host | Length | Body bytes | Result |
|---|---|---|---:|---:|---|
| runtime archive | 302, 200 | `release-assets.githubusercontent.com` | 11,413,655 | 0 | passed |
| release page | 200 | `github.com` | not an identity check | 0 | passed |

`byteDigestVerified` stays false. The archive byte digest is not verified until a later approved transfer. The terminal query shape is `signed-redacted`. The signed query value was not stored.

### Candidate routes

| Path | Class | Status chain | Terminal host | Length | Identity | Body bytes | Result |
|---|---|---|---|---:|---|---:|---|
| `onnx/model_q4.onnx` | LFS | 302, 200 | `us.aws.cdn.hf.co` | 300,023 | `b08d60cf225fa47f670925502960610f283518bf4afab0cf9903e52608c2b17a` | 0 | passed |
| `onnx/model_q4.onnx_data` | LFS | 302, 200 | `us.aws.cdn.hf.co` | 2,842,501,120 | `71e1f22ae5c4a7c43ad81aa5297c669e6a7b5c22fee988f7f81b87b511c0b6d2` | 0 | passed |
| `tokenizer.json` | LFS | 302, 200 | `us.aws.cdn.hf.co` | 11,574,059 | `34538cb968238aa1919186ee7d38e97bb4af7e007ff84e68f983223a8bcf7a9f` | 0 | passed |
| `tokenizer_config.json` | Git metadata | 307, 200 | `huggingface.co` | 56,919 | `4c19f07d0aa954f1bbd6e9392f4e9fb333b5f15d` | 0 | passed |
| `chat_template.jinja` | Git metadata | 307, 200 | `huggingface.co` | 5,575 | `b0a0ad812c47966a947564e8cb0607374d36286c` | 0 | passed |
| `config.json` | Git metadata | 307, 200 | `huggingface.co` | 2,056 | `412b7c049201251bd098e52f0b18b5883871c4bc` | 0 | passed |
| `special_tokens_map.json` | Git metadata | 307, 200 | `huggingface.co` | 289 | `190d5624dbbc1ad56f2f34c9d58e03fef7e5328b` | 0 | passed |
| `generation_config.json` | Git metadata | 307, 200 | `huggingface.co` | 182 | `5339609fb994a8644fe865353cf0f1d3ee0130c8` | 0 | passed |

Signed query values were not persisted. The checkpoint and the redacted summary contain no `?`, `Signature=`, `X-Amz-`, `X-Xet-`, `Key-Pair-Id`, or `token=` text. Route-evidence digest: `095bf36fc25f0f6e4a34eb01b2a88c5c214bcc70a75a0d5db23e1375008a8deb`. Candidate body bytes accepted: `0`. Runtime body bytes accepted: `0`.

## 4. Storage and historical isolation

- Current free bytes: `1261562179584`
- Recomputed required floor: `7655573384` (floor `7614409548` plus staging `41098300` plus reserve `65536`)
- Filesystem/device: `ext4`, device `64513`
- Free-space status: `meets-floor`
- Runtime staging root: `/var/tmp/patchpilot-evals-track12n/147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942/runtime-staging`
- Runtime verified root: `/var/tmp/patchpilot-evals-track12n/147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942/runtime-verified`
- Candidate quarantine root: `/var/tmp/patchpilot-evals-track12n/147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942/candidate-quarantine`
- Candidate verified root: `/var/tmp/patchpilot-evals-track12n/147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942/candidate-verified`
- Root absence, ownership, mode and symlink checks: absent, created false, planned mode `0700`, symlink-free, parent operator-controlled
- Same-filesystem promotion pairs: runtime staging to runtime verified, and candidate quarantine to candidate verified, both on device `64513`
- Historical payload manifest: `82bfcbbd039195f8e92980c55233c7a34033eb300ea1703c44972f34b6c794cd`, unchanged
- Historical evidence manifest: `772db7997acf3baf989304534259b290be34cc881af5787032d22c23ddc5a9b0`, seals match
- Historical candidate absent from sandbox: `historicalCandidateMounted` false
- Historical write/cleanup authority: false
- Roots created before approval: false
- Prefix `patchpilot-evals-track12n` after the pre-approval checkpoint: absent
- Mount decision: `ok`
- Cleanup scope: `attempt-root-only`, confined to the attempt prefix, historical roots excluded, promoted roots excluded
- Age-cleanup rules observed: 2, `passFailCriterion` false. The redacted summary keeps the count and clears the rule text.
- Isolation prerequisites: `bwrap`, `systemd-run`, `systemctl`, and `prlimit` present; `quietHost` true; `sandboxLaunched` false; `seccompClaimed` false

## 5. Machine checkpoint and operator approval

- Fresh attempt ID: `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`
- Attempt consumed before approval: false
- Local checkpoint path/mode: `candidates/local-records/track12n-operator-checkpoint.json`, mode `0600`
- Binding checkpoint digest: `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`
- Redacted summary path/mode: `candidates/local-records/track12n-checkpoint-summary.json`, mode `0600`
- Redacted checkpoint digest: `035634f0b8f1cc42831c2d6e1fc317b1b43efd146c61847cc362d8974f9f89b7`
- Plan/checkpoint/attempt/root/route/storage binding: plan `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`, identity `e28fad238542ab0204b7faac0db44b64235f5a492170f4cd7662d90c95886500`, ABI `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`, source `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`, route observation `095bf36fc25f0f6e4a34eb01b2a88c5c214bcc70a75a0d5db23e1375008a8deb`, both historical manifests, ext4 device `64513`, free bytes `1261562179584`, required bytes `7655573384`, and the four proposed roots
- Principal Architect checkpoint verdict: `APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION`
- Rudolf explicit operator approval: received `2026-12-18T11:37:00Z` from Rudolf Musika for attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`
- Approval binding check: passed for the plan digest, checkpoint digest, canonical identity, attempt ID, ABI contract, runtime source, route observation, both historical manifests, `ext4`, device `64513`, checkpoint free bytes `1261562179584`, required bytes `7655573384`, and the four child roots under `/var/tmp/patchpilot-evals-track12n/147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`
- Approval record: `candidates/local-records/track12n-operator-approval.json`, mode `0600`. The committed plan file was not rewritten, so its `operatorApproval` stays `not-issued` and its `attemptId` stays `not-issued`
- Single-use approval validation: passed. The executor bound the approval, then wrote `candidates/local-records/track12n-attempt-consumed.json`
- Transfer authorized for this one consumed attempt: the local approval bound the transfer. The committed plan field `payloadTransferAuthorized` stays false
- Principal Architect checkpoint review: `approved` on 2026-12-18, verdict `APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION`, for the same plan, checkpoint, identity, and attempt
- Pre-body revalidation: passed. Filesystem `ext4`, device `64513`, current free bytes `1258868899840`, required `7655573384`, status `meets-floor`. Routes matched the sealed observation with 0 body bytes. Historical manifests unchanged. ABI contract `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66` unchanged. Roots absent.

The redacted summary removes the device id and the tmpfiles rule text. `signedQueryValuesRedacted` is true. Approval of this attempt binds the full checkpoint digest, which includes the device id. The summary digest is a separate redacted document.

The consumed Track 12L attempt is recorded on the checkpoint as `consumedAttemptId` and `consumedAttemptReusable` false. It was not reused.

The checkpoint review is recorded. The pre-body gates passed, including live free bytes `1258868899840` with status `meets-floor` on the same `ext4` device `64513`. The committed plan file stays unchanged. The attempt then proceeded and is now consumed.

## 6. Fresh runtime acquisition (post-approval only)

Command: `corrected-abi-acquire` with the local approval, parent `/var/tmp`, runtime cache `/var/tmp/patchpilot-evals-track8a/runtime-cache`, and model cache `/var/tmp/patchpilot-evals-track8a/model-cache`.

- Approval validation and root creation: passed. `runtime-staging` and `candidate-quarantine` were created mode `0700` under `/var/tmp/patchpilot-evals-track12n/147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`. `runtime-verified` and `candidate-verified` were not created
- Accepted body bytes: `2865853878` (archive `11413655` plus candidate logical bytes `2854440223`)
- Archive observed bytes: `11413655`
- Archive local SHA-256: `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Archive sealed digest match: passed
- Safe extraction and exact inventory: passed. The executor advanced past extraction, so the required member counts were one factory header, one C API header, one library, one license, and one notice
- Library local SHA-256: `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea` (`libonnxruntime.so.1.31.1`, 29,345,384 bytes)
- Header/global-symbol/ABI checks: passed inside the executor, because the attempt phase advanced from `runtime` to `candidate`. Independent reads of the preserved archive match `cpu_provider_factory.h` SHA-256 `0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47` and `onnxruntime_c_api.h` SHA-256 `43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa`. `nm -D` shows one global text symbol `OrtSessionOptionsAppendExecutionProvider_CPU@@VERS_1.31.1`. The factory header was consumed for the ABI check and was not written into the payload tree. An independent archive read also matches `onnxruntime_cxx_inline.h` SHA-256 `908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be`. That member is not an executor gate
- Dependency closure and provider policy: passed. A later read of the extracted library recomputed closure `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Runtime verification seal: `not-issued`. The state machine stopped at `transfer-rejected` and did not reach `verified-unsealed`

## 7. Candidate acquisition (post-approval only)

| File | Expected bytes | Observed bytes | Local SHA-256 | Identity check | State |
|---|---:|---:|---|---|---|
| `onnx/model_q4.onnx` | 300023 | 300023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` | sealed SHA-256 matched | matched |
| `onnx/model_q4.onnx_data` | 2842501120 | 2842501120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` | sealed SHA-256 matched | matched |
| `tokenizer.json` | 11574059 | 11574059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` | sealed SHA-256 matched; JSON parsed | matched |
| `tokenizer_config.json` | 56919 | 56919 | `0f0673f9fa75dec75a5a4355187a9b5da6a07416cfd9f2b3b39e2a7f0d8d59d6` | upstream digest unavailable; local digest recorded; JSON parsed | matched |
| `chat_template.jinja` | 5575 | 5575 | `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` | canonical template digest matched | matched |
| `config.json` | 2056 | 2056 | `785178cae2140c0fe64dd7cf1f8ddb12c79f180661643ed6f08900960f261745` | upstream digest unavailable; local digest recorded; JSON parsed | matched |
| `special_tokens_map.json` | 289 | 289 | `12403efb970f069ba62ddf3b66166a27254be4a198166b61ad1ee604bd3a4515` | upstream digest unavailable; local digest recorded; JSON parsed | matched |
| `generation_config.json` | 182 | 182 | `3458d62b3f9654f4bbe285223b0f4e5a1e67cae61c92bb6aeaadf04468bf9e01` | upstream digest unavailable; local digest recorded; JSON parsed | matched |

- Inventory closure (8 files, 2,854,440,223 bytes): byte sum matched. The executor then rejected the inventory because its directory walk is sorted and the plan file order is not. The sorted walk equals the sorted plan paths. The failure code is `inventory-mismatch`
- Unsafe/unexpected object scan: the quarantine contains those eight regular files and no symlink. Mode of each transferred file is `0444`
- Verified-unsealed quarantine state: `not-reached`

## 8. Graph inspection and CPU-only no-Run proof

- Graph parse, IR/opset, inputs/outputs/dtypes/shapes: `not-started`
- External-data confinement: `not-evaluated`
- Quantization/KV cache/logits/custom-domain inventory: `not-started`
- Graph/provider plausibility: `not-started`
- Correct global CPU symbol and ABI invocation: the extracted library passed `require_cpu_provider_abi` before the candidate stop. The hardened child was not launched, so the ABI was not invoked on a session
- CPU provider list: `not-observed`
- Session created: false
- `Run` invoked: false. `child_source_prohibits_run()` is true for `corrected_abi_load_main.py`, and that child was not executed. `sandboxLaunched` stays false. `seccompClaimed` stays false
- Network/mount/cgroup/stdout/cleanup evidence: no hardened child, so no mount, cgroup, or child stdout evidence
- Result: `withheld`

## 9. Seal, promotion, failure and closeout

- Runtime seal digest: `not-issued`
- Candidate seal digest: `not-issued`
- Same-device atomic no-replace promotion: `not-attempted`
- Read-only promoted roots: absent
- Attempt final state and consumed status: `transfer-rejected`; consumed true
- Failure code: `inventory-mismatch`
- State transitions: `awaiting-operator-approval` to `approved`; `approved` to `transferring`; `transferring` to `transfer-rejected`
- Attempt-scoped cleanup and preserved evidence: cleanup was not performed. The sealed cleanup policy has `authorized` false, `performed` false, and `committedEvidenceDeletion` `prohibited`. The staging tree and quarantine remain at the attempt prefix as the failure evidence
- Historical artifacts untouched: passed. A post-failure reread returned payload manifest `82bfcbbd039195f8e92980c55233c7a34033eb300ea1703c44972f34b6c794cd`, evidence manifest `772db7997acf3baf989304534259b290be34cc881af5787032d22c23ddc5a9b0`, `payloadUnchanged` true, `evidenceSealsMatch` true, and `mutationPerformed` false
- Closeout digest: `not-issued`
- Verdict: `CANDIDATE ACQUISITION FAILED`
- Disposition: `candidate-acquisition-failed`

## 10. Ordered task progress

| Task | Result | Evidence | State |
|---|---|---|---|
| 1. Baseline | ancestry, seals, consumed attempt, and lockfile match | section 1 | passed |
| 2. Plan/preflight | plan sealed; zero-body revalidation, routes, storage, historical manifests, and isolation prerequisites passed; no roots created | sections 2–4 | passed |
| 3. Checkpoint/stop | one unconsumed attempt and a mode `0600` checkpoint | section 5 | passed |
| 4. Approval | binding matched; checkpoint review `approved`; roots created | section 5 | passed |
| 5. Acquisition | runtime bytes, ABI, and closure matched; candidate bytes matched; inventory order rejected | sections 6–7; accepted body bytes `2865853878` | failed |
| 6. No-Run qualification | not started after the candidate stop | no graph load, no session, `Run` not invoked | withheld |
| 7. Closeout/verification | seal and closeout not issued; attempt consumed | section 9 | failed |
| 8. Architect handoff | failure evidence returned before commit | this record | failed |

## 11. Deviations and changed files

| Deviation ID | Condition | Authority/scope impact | Decision | Approved by | State |
|---|---|---|---|---|---|
| none | the committed specification stayed the Session plan | none | none | not required | passed |

| Path | Purpose | Within scope | Notes |
|---|---|---|---|
| `candidates/authorization/corrected-abi-acquisition-plan.json` | fresh acquisition plan | yes | digest `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`; `attemptId` stays `not-issued` |
| `schemas/corrected-abi-acquisition-plan.schema.json` | closed plan schema | yes | |
| `candidates/authorization/corrected-abi-preflight.json` | canonical preflight authority | yes | identity `e28fad238542ab0204b7faac0db44b64235f5a492170f4cd7662d90c95886500`; host evidence excluded |
| `schemas/corrected-abi-preflight.schema.json` | closed preflight schema | yes | |
| `src/patchpilot_intelligence_evals/corrected_abi_acquisition.py` | plan builder and validator | yes | no acquire command |
| `src/patchpilot_intelligence_evals/corrected_abi_preflight.py` | zero-body host preflight | yes | host command stays outside CI |
| `src/patchpilot_intelligence_evals/corrected_abi_execution.py` | one-attempt host acquisition | yes | command `corrected-abi-acquire`; outside CI; does not call Run |
| `src/patchpilot_intelligence_evals/corrected_abi_load_main.py` | hardened no-Run child | yes | not launched; log name `patchpilot-track12n-load` |
| `candidates/local-records/track12n-operator-approval.json` | local approval binding | yes | gitignored; mode `0600` |
| `candidates/local-records/track12n-attempt-consumed.json` | consumed-attempt marker | yes | gitignored; mode `0600` |
| `candidates/local-records/track12n-attempt-state.json` | attempt outcome | yes | gitignored; mode `0600`; disposition `candidate-acquisition-failed` |
| `src/patchpilot_intelligence_evals/cli.py` | command registration | yes | host command runs before the network guard |
| `src/patchpilot_intelligence_evals/schemas.py` | schema registry | yes | three Track 12N schema names |
| `.github/workflows/validate.yml` | repository contract step | yes | validators only |
| `tests/test_corrected_abi_acquisition.py` | plan, preflight, and attempt tests | yes | |
| `tests/test_repository.py` | command list and document inventory | yes | |
| `tests/test_workflows.py` | workflow order and host-command exclusion | yes | |
| `README.md` | command list and Track 12N paragraph | yes | |
| `docs/architecture/corrected-abi-controlled-acquisition.md` | architecture note | yes | |
| `docs/operations/track12n-controlled-acquisition.md` | operator command | yes | |
| `docs/execution-records/intelligence-track-12n.md` | this live record | yes | accepted review |
| `docs/provenance/track12n-implementation-review.md` | acceptance narrative | yes | |
| `candidates/authorization/track12n-implementation-review.json` | sealed review | yes | digest `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35` |
| `schemas/track12n-implementation-review.schema.json` | closed review schema | yes | |
| `src/patchpilot_intelligence_evals/track12n_implementation_review.py` | review builder | yes | does not call Run |
| `src/patchpilot_intelligence_evals/track12n_review_cli.py` | review validator | yes | |
| `tests/test_track12n_implementation_review.py` | review tests | yes | |
| `AGENTS.md` | acceptance rule | yes | Track 12N bullet |
| `candidates/local-records/track12n-operator-checkpoint.json` | machine checkpoint | yes | gitignored; mode `0600` |
| `candidates/local-records/track12n-checkpoint-summary.json` | redacted summary | yes | gitignored; mode `0600` |

## 12. Verification gate

| Check | Exit code | Result | Count/digest/evidence |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages; `Checked 17 packages in 0.14ms` |
| Ruff format/lint | 0 | passed | `795 files already formatted`; `ruff check` all checks passed |
| strict mypy | 0 | passed | `Success: no issues found in 511 source files` |
| unrestricted pytest | 0 | passed | 1216 passed in 813.81s |
| Track 12L/12M review validators | 0 | passed | 12L review `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2`; 12M review `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`; ABI contract `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66` |
| Track 12N plan/preflight/approval/closeout validators | 0 / pending | pending | plan and preflight validators were `ok` before transfer. No approval or closeout validator exists for this failed attempt, and no closeout digest was issued |
| all merged validators | pending | pending | not replayed |
| synthetic negative security tests | 0 / pending | pending | Track 12N tests cover binding, redaction, isolation without launch, one unconsumed attempt, revalidation drift, a rejected prefix, and absent roots; approval, extraction, `Run`, and promotion negatives remain pending |
| corpus/baseline/fixture/comparison/calibration | 0 / pending | pending | corpus status `pass`, 24 cases, digest `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`; baseline `productionReady` false; fixture, comparison, and calibration commands were not replayed |
| workflow/dependency policy | 0 | passed | workflow-policy status `ok`, 3 workflows, 5 pinned actions, ruleset `not-applied`; dependency policy status `ok`, 19 packages, denied 0 |
| docs/relative links | 0 | passed | `test_relative_links_resolve` exited 0 after this record was written |
| prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz`; tracked name `candidates/authorization/finalist-tokenizer.json` is the existing authorization record |
| `git diff --check` | 0 | passed | clean after the verification counts |
| Git status and untracked inventory | 0 | passed | section 11; `pyproject.toml` and `uv.lock` unchanged; checkpoint files stay gitignored |

`test_relative_links_resolve` and `git diff --check` were run again after the earlier pytest count was recorded. After the failed attempt, Ruff passed on the acquisition modules, strict mypy reported no issues in `corrected_abi_execution.py`, `corrected_abi_load_main.py`, and `cli.py`, and pytest passed `tests/test_corrected_abi_acquisition.py`, `test_help_lists_commands`, and `test_validation_jobs_keep_existing_coverage` (11 tests). The unrestricted suite was not rerun after those modules were added. The earlier 1216-pass result predates `corrected-abi-acquire`.

The review-remediation session reran the unrestricted suite and the repository contract commands. Those results follow.

### Review-remediation verification

| Gate | Exit code | Result | Count/digest/evidence |
|---|---:|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages; `Checked 17 packages in 0.13ms` |
| `uv run ruff format --check .` | 0 | passed | 801 files already formatted |
| `uv run ruff check .` | 0 | passed | all checks passed |
| `uv run mypy src tests` | 0 | passed | 516 source files; no issues |
| `uv run pytest` | 0 | passed | 1219 passed, 0 skipped, elapsed 893.610s |
| Track 12N plan validation | 0 | passed | `corrected-abi-acquisition-plan-validation` |
| Track 12N preflight validation | 0 | passed | `corrected-abi-preflight-validation` |
| Track 12N implementation-review validation | 0 | passed | review digest `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35` |
| Track 12M ABI and review validation | 0 | passed | ABI `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`; review `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412` |
| Track 12L implementation-review validation | 0 | passed | review `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2` |
| Argument-free merged validators | 0 | passed | 236 commands, 0 failed, elapsed 231.625s |
| Corpus validation | 0 | passed | status `pass`, 24 cases, digest `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c` |
| Baseline evaluation | 0 | passed | `productionReady` false |
| Fixture, comparison, and calibration | 0 | passed | 8 manifests, 8 result validations, comparison `winner` null and status `comparable`, calibration digest `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, `approvalStatus` `not-approved`, `productionReady` false |
| Argument-bearing boundary validators | 0 | passed | `real-candidate-manifest-validation`, `artifact-verification-validation`, and `runtime-artifact-verification-validation`; each `productionReady` false |
| Workflow-policy validation | 0 | passed | status `ok`, 3 workflows, 5 pinned actions, ruleset `not-applied` |
| Dependency-architecture-policy validation | 0 | passed | status `ok`, 19 packages, denied 0 |
| Docs/relative links | 0 | passed | `test_relative_links_resolve` after this table |
| Prohibited-artifact scan | 0 | passed | 0 matching names in the repository |
| `git diff --check` | 0 | passed | clean after this table |

No Track 12N approval validator exists. No Track 12N closeout validator exists. Neither was run, and neither is recorded as passed. The closeout digest stays `not-issued`. The fixture commands wrote synthetic results under the gitignored `build/track12n-review` directory. They did not call ONNX Runtime `Run` and did not touch the preserved attempt roots. `pytest` collected 1219 tests in 222 files. The effective user id was 1000, so the root-only skip did not apply. The six test modules that contain every `pytest.skip` call were rerun and produced 26 passes and 0 skips. `.pytest_cache/v/cache/lastfailed` was empty after the full suite.

`test_relative_links_resolve` and `git diff --check` were run again after this table was written.

## 13. Scope and mutation proof

| Assertion | Required | Observed | State |
|---|---|---|---|
| Consumed Track 12L attempt mutated | false | review digest unchanged; quarantine `empty`; historical Track 12L paths absent from the diff | passed |
| Historical artifacts modified | false | payload and evidence manifests matched; historical Track 12K and Track 12M records absent from the diff | passed |
| Dependency/lockfile changed | false | `pyproject.toml` and `uv.lock` have no diff | passed |
| `Run`/inference/tokenization | false | `runInvoked` false; `graphLoaded` false; `modelSessionCreated` false; `candidateExecuted` false; the load child was not launched | passed |
| Memory qualification/six-run screen | false | not performed | passed |
| Candidate selection/production authority | false | `selectionOutcome` `no-selection`; `productionReady` false; `calibrationStatus` `not-approved`; `comparisonWinner` null; `weightedScore` null; `empiricalScreenPassed` false | passed |
| No unauthorized retry/replacement attempt | true | one fresh attempt was issued and is now consumed; it was not retried; the consumed Track 12L attempt was not reused; no replacement attempt was issued | passed |
| Inventory comparator modified | false | `corrected_abi_execution.py` still compares the sorted directory walk with the plan order | passed |
| External failure evidence deleted or rewritten | false | runtime staging and candidate quarantine remain; this review did not chmod, delete, or rewrite them | passed |

## 14. Independent verification and Principal Architect review

- Independent verifier: a fresh read-only reviewer that did not own the acquisition implementation or this review update.
- Principal Architect checkpoint review: `approved` on 2026-12-18, verdict `APPROVED FOR EXPLICIT OPERATOR AUTHORIZATION`.
- Principal Architect outcome review: `accepted` on 2026-12-18. Verdict `CANDIDATE ACQUISITION FAILED`. Final disposition `candidate-acquisition-failed`. Failure code `inventory-mismatch`. The acceptance is section 17.
- Bounded corrections: the prospective inventory correction is recorded in section 17 and was not applied. `replacementPlanDigest` stays `not-issued`. The consumed attempt stays non-reusable.
- Canonical review digest: `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`, produced by `review_digest`.
- The verifier confirmed the attempt identity: plan `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`, checkpoint `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`, attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`, ABI `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`, runtime source `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`, and the review digest above. The committed plan fields `operatorApproval` and `attemptId` stay `not-issued`.
- The attempt record is consumed. State `transfer-rejected`. Failure code `inventory-mismatch`. Disposition `candidate-acquisition-failed`. `attemptResumable` stays false.
- The verifier hashed the preserved archive, library, and eight quarantine files. Each size and SHA-256 matched section 17. `closure_digest()` returned `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`. The review records that digest as matched, with `reachedByExecutor` true. The attempt phase is `candidate`. `_verify_runtime` raises `provider-unresolved` when the closure digest differs, and the phase becomes `candidate` only after that function returns. `_finish` has no closure-digest field. The first pass treated that omitted field as a blocking finding. The confirming pass withdrew it. The state file was not rewritten.
- The sorted quarantine walk equals the sorted plan paths and differs from the plan order. The review records `inventoryVerificationGate` as `failed`. The comparator in `corrected_abi_execution.py` still compares the sorted walk with the plan order.
- Quarantine contents: 8 regular files, 1 directory, 0 symlinks, 0 unexpected paths, and 0 missing paths. The eight files are mode `0444`.
- Graph inspection stays `not-started`. External-data confinement stays `not-evaluated`. `sandboxLaunched`, `modelSessionCreated`, `runInvoked`, `candidateExecuted`, and `graphLoaded` stay false.
- `runtime-verified` and `candidate-verified` are absent. No seal file is present. Promotion stays `not-attempted`. Both verification seals stay `not-issued`. The closeout digest stays `not-issued`. `runtime-staging` and `candidate-quarantine` remain directories, mode `0700`, and are not symlinks.
- Historical Track 12L and Track 12M review files, schemas, provenance, and the CPU ABI contract are absent from `git diff HEAD`. Their review digests remain `00491cb7cd1445862c09302da63eaeaf490e3062ba358573bcf6ca1bda27a8d2` and `7b3793665e7812a2ed4cd5c8a53b3bc4b827495b62ca7604cd603730cb3f5412`. Track 12L attempt `fb55e95a7b4aeaa6717ee2c3bfa6035f76e001fded24dc123eca0a7aa140b064` stays consumed.
- Fingerprints before the confirming pass, recomputed afterward with the same three hashes:
  - `git status --short --branch` SHA-256 `5f0707f137b217b13accbaad598e21d540d72d28070d561e01440380c9b36f40`, 1,304 bytes
  - `git diff HEAD` SHA-256 `aeb3601b55e99a806eb46b265bcc98a07a4757f9cf889a0fbe25684206e9d905`, 80,511 bytes
  - untracked content inventory SHA-256 `032891202924cbda31c6b19a544916cde957a78ed6af1eab3127110681058367`, 393,496 bytes, 17 files
- Those fingerprints describe the tree before this section replaced the pending verifier lines. The read-only passes left the fingerprints unchanged. This section was written after that match.
- Blocking findings: none
- Final independent verification: `pass`

## 15. Final authority state

```text
acquisitionDisposition: candidate-acquisition-failed
attemptState: transfer-rejected
attemptId: 147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942
attemptConsumed: true
operatorApproval: received-binding-matched
payloadTransferAuthorized: false
acquisitionAuthorized: false
principalArchitectCheckpointReview: approved
freshRuntimeVerified: false
candidatePromoted: false
providerBindingDynamicallyVerified: false
graphLoaded: false
modelSessionCreated: false
runInvoked: false
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

## 16. Proposed outcome commit and post-merge

- Proposed success commit: withheld. The attempt did not verify and promote the candidate
- Proposed failure closeout, after Principal Architect review: `docs(evals): record Track 12N candidate inventory failure`
- Required PR checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review.
- PR, merge SHA, merged checks, and main synchronization: `pending`.

## 17. Principal Architect review

- Status: `accepted-by-principal-systems-architect`
- Review date: 2026-12-18
- Review authority: PatchPilot Principal Systems Architect
- Attempt verdict: `CANDIDATE ACQUISITION FAILED`
- Final disposition: `candidate-acquisition-failed`
- Failure code: `inventory-mismatch`
- Attempt state: `transfer-rejected`
- Attempt consumed: `true`
- Approval binding: `valid`
- Principal Architect checkpoint review: `approved`
- Inventory comparator modified: `false`
- Failed check bypassed: `false`
- Inventory verification gate: `failed`
- Review digest: `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`
- Evidence: [track12n-implementation-review.json](../../candidates/authorization/track12n-implementation-review.json), [track12n-implementation-review.md](../provenance/track12n-implementation-review.md), this record, the local approval, the consumed attempt, and the preserved runtime staging tree and candidate quarantine

The approval bound plan digest `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`, checkpoint digest `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`, attempt ID `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`, ABI contract `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`, and runtime source `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`. That attempt is consumed and is not reusable. The committed plan file was not rewritten, so its `operatorApproval` stays `not-issued` and its `attemptId` stays `not-issued`.

### Verified byte identities

| Identity | Bytes | SHA-256 | Result |
|---|---:|---|---|
| `onnxruntime-linux-x64-1.31.1.tgz` | 11,413,655 | `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9` | matched |
| `libonnxruntime.so.1.31.1` | 29,345,384 | `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea` | matched |
| dependency closure | not a file size | `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd` | matched |
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` | matched |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` | matched |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` | matched |
| `tokenizer_config.json` | 56,919 | `0f0673f9fa75dec75a5a4355187a9b5da6a07416cfd9f2b3b39e2a7f0d8d59d6` | matched |
| `chat_template.jinja` | 5,575 | `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` | matched |
| `config.json` | 2,056 | `785178cae2140c0fe64dd7cf1f8ddb12c79f180661643ed6f08900960f261745` | matched |
| `special_tokens_map.json` | 289 | `12403efb970f069ba62ddf3b66166a27254be4a198166b61ad1ee604bd3a4515` | matched |
| `generation_config.json` | 182 | `3458d62b3f9654f4bbe285223b0f4e5a1e67cae61c92bb6aeaadf04468bf9e01` | matched |

Accepted body bytes are 2,865,853,878. The corrected CPU ABI static check passed. `cpu_provider_factory.h` SHA-256 `0de52d129c718c07ee71a16b4953d8d483df019746a11caad77a0650a2f4ed47` and `onnxruntime_c_api.h` SHA-256 `43d584f596ef66820421317df32a79a95fc1d39ee46cb3971a870c08d8ba4baa` matched. An independent archive read also matched `onnxruntime_cxx_inline.h` SHA-256 `908a50414c3f67f32fd556cd16f7779fa78380e12e9d08e44f5e6f66b965a7be`. That member is not an executor gate. Dynamic provider binding stays unverified.

### Ordering defect

The expected plan contains eight files in this order: `onnx/model_q4.onnx`, `onnx/model_q4.onnx_data`, `tokenizer.json`, `tokenizer_config.json`, `chat_template.jinja`, `config.json`, `special_tokens_map.json`, `generation_config.json`. The observed quarantine contains those eight regular files. The directory walk was sorted. The sorted walk equals the sorted plan paths. Comparing the sorted walk with the original plan order produced `inventory-mismatch`. No unexpected file or symlink was reported. This is an inventory-ordering implementation defect, not evidence of artifact corruption. The inventory verification gate is not passed.

### Incomplete downstream qualification

Graph inspection stays `not-started`. External-data confinement stays `not-evaluated`. `sandboxLaunched` stays false. `modelSessionCreated` stays false. `runInvoked` stays false. `candidateExecuted` stays false. The runtime verification seal stays `not-issued`. The candidate verification seal stays `not-issued`. Promotion stays `not-attempted`. The closeout digest stays `not-issued`. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false.

### Prospective correction

A later Session must compare inventory membership independently of enumeration order, reject duplicate, unexpected, and missing paths, validate exact file types, sizes, and SHA-256 values, reject symlink and path traversal, use deterministic canonical ordering only for serialization, preserve the sealed acquisition-plan identity, and provide synthetic shuffled-order regression tests. The correction does not authorize reuse of the consumed attempt. Any new transfer requires a fresh plan and a fresh operator checkpoint. `replacementPlanDigest` stays `not-issued`. This review does not apply that correction.

## 18. Final frozen authority

```text
acquisitionDisposition: candidate-acquisition-failed
verdict: CANDIDATE ACQUISITION FAILED
failureCode: inventory-mismatch
attemptState: transfer-rejected
attemptId: 147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942
attemptConsumed: true
attemptResumable: false
operatorApproval: valid
committedPlanOperatorApproval: not-issued
principalArchitectCheckpointReview: approved
principalArchitectReview: accepted
runtimeArchiveSha256: matched
runtimeLibrarySha256: matched
dependencyClosure: matched
cpuAbiStaticCheck: passed
candidateFileCount: 8
candidateFileSizes: matched
candidateFileSha256: matched
acceptedBodyBytes: 2865853878
inventoryMembership: consistent-with-expected-paths
inventoryOrderingComparison: failed
inventoryVerificationGate: failed
graphInspection: not-started
externalDataConfinement: not-evaluated
sandboxLaunched: false
dynamicProviderBindingVerified: false
modelSessionCreated: false
runInvoked: false
candidateExecuted: false
runtimeVerificationSeal: not-issued
candidateVerificationSeal: not-issued
promotion: not-attempted
closeoutDigest: not-issued
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
acquisitionAuthorized: false
payloadTransferAuthorized: false
reviewDigest: 92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35
```

Post-merge fields stay pending. No commit, push, pull request, merge, release, or deployment was performed.
