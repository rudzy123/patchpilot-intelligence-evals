# Intelligence Track 12I Execution Record

## Record Status

- **Session:** Intelligence Track 12I
- **Specification:** `docs/specs/intelligence-track-12i.md`
- **Branch:** `docs/intelligence-track-12i-runtime-path-decision`
- **Status:** `passed`
- **Final verdict:** `WAIT FOR EXACT RUNTIME RESTORATION`
- **Principal Architect review:** `accepted-by-principal-systems-architect`
- **Canonical review digest:** `aa42c4714a2f6c9a038885c1aaabe2aeda0d5a4902f2ab74fe3129761b9a3d18`

`WAIT FOR EXACT RUNTIME RESTORATION` is the sealed decision-token name. `restorationObserved` is true. `furtherWaitingRequired` is false. The decision digest in section 9 is the sealed path-decision digest. It is not this review digest.

Allowed states used here: `passed` for completed evidence, `pending` for Principal Architect review.

## 1. Authority and Baseline

| Evidence | Expected | Observed | Status |
|---|---|---|---|
| Main synchronized | true | `HEAD^` equals `origin/main` at `a0bbcbd5235c98fae9d216921e7dda2353bdff56` | passed |
| Authority parent equals origin/main | true | same parent; `HEAD` is `7ebe7c281136eabc5bd7e85e4d4136c87b91913e` | passed |
| Track 12H merged | true | `origin/main` subject is `Merge pull request #30 from rudzy123/docs/intelligence-track-12h-runtime-source-authority`; review validator returns that verdict | passed |
| Track 12H verdict | `RUNTIME ASSET OFFICIALLY UNAVAILABLE` | `RUNTIME ASSET OFFICIALLY UNAVAILABLE` | passed |
| Runtime source authority sealed | false | `runtimeSourceAuthoritySealed` false | passed |
| Track 12G checkpoint | non-approvable/non-reusable | `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433`; both flags false | passed |
| Attempt/root/payload/session/Run | absent | attempt `not-issued`; payload bytes 0; graph, session, and Run false | passed |
| Dependencies | unchanged | `pyproject.toml` and `uv.lock` have an empty diff against `HEAD` | passed |

`HEAD` is the specification commit `docs(spec): define Intelligence Track 12I`. The outcome commit was not created.

Track 12H baseline digests, recomputed by the decision builder and by the Track 12H review validator:

| Record | Digest |
|---|---|
| Release metadata | `12410631c3db72f26c393ca55ee9efab58c182d5deec54c45e472293982dcf39` |
| Route policy | `643c0f3e9f6ee3a01c9f0b5bd02bca0827d8698ac1dc06a5f506f236b5630f75` |
| Source authority | `18b83182066ab756c428043960c6eeaadc37339cfd0a7932d9fde154a11347ca` |
| Checkpoint disposition | `ba4124e07cd85b40614508117bb860c39ac8e29f43cca6c78deb90e7e911413b` |
| Implementation review | `eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd` |

`track12hRecordRecomputed` is true. `authorityVersion` stays `not-issued`. `replacementPlanDigest` stays `not-issued`. `metadataBindsAsset` stays false on the historical Track 12H record. That 2026-12-05 release-by-tag 404 remains the historical fact. This session does not rewrite it.

## 2. Original Candidate State

- Candidate: `HuggingFaceTB/SmolLM3-3B-ONNX`
- Revision: `583cadea149c60c0a737786f61ace5775e165d99`
- Precision/format: `q4 / onnx`
- Graph path: `onnx/model_q4.onnx`
- External data path: `onnx/model_q4.onnx_data`
- `useExternalDataFormat`: true
- `externalDataSiblingPresent`: true
- Graph identity digest: `2b052d7ec371d1d49b73a114af91f857eba3c664ed859855bd39ec3becdd9de6`
- Runtime identity digest: `90610e518a276b8ede103ae435ec72828c203991fb74b92ee1cf49a14b3a7547`
- Runtime version tag: `v1.31.1`
- Runtime class: `plausible-requires-load-proof`
- `pinnedRuntimeVersionVerified`: false
- `customOperatorIdentified`: false
- Opset status: `unresolved`
- Quantization-operator status: `unresolved`
- External-data path behavior: `unresolved`
- `graphLoaded`: false
- Candidate evidence reusable for the preserved runtime contract: true
- Candidate mandatory failures observed in this session: none
- Selected: `false`
- Production ready: `false`

The historical SmolLM3 inventory, template, rendering protocol, and acquisition-plan records stay in place. This session does not create a replacement acquisition plan. Consumed Track 12D and Track 12F plan digests stay consumed.

## 3. Official Runtime Landscape

Retrieval date is 2026-12-08. GitHub API version is `2026-03-10`. Repository id is `156939672`, private false. Response bodies were not retained. The sealed response SHA-256 values are the observations. No archive byte was accepted. No `Range` header was sent.

| Exact release | Release identity | Linux x64 CPU asset | Size | Official digest | CPU EP | Availability | Qualification notes | Status |
|---|---|---|---:|---|---|---|---|---|
| `v1.31.1` preserved contract | release `424667771`; tag commit `6af1a932e2286d5c58166085d24c68783033edee`; target `rel-1.31.1` is not a SHA | asset `679207935`, `onnxruntime-linux-x64-1.31.1.tgz` | 11413655 | `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`, status `matches-sealed-archive` | default CPU named; in-archive composition unobserved | release-by-tag HTTP 200 at `2026-12-08T10:48:56Z`; asset `uploaded`; not draft; not prerelease; `immutable` false | same pin; load proof still required | passed |
| `v1.32.0` replacement candidate | release `443959689`; tag commit `fab30a46491a40f5e4c968b80e8a59acbbb91b53`; target `rel-1.32.0` is not a SHA | asset `743056229`, `onnxruntime-linux-x64-1.32.0.tgz` | 13425244 | `sha256:bb169b7e374731730d2ae406fb39de7be4b315f413a9132efe896261c31bb503`, status `official-digest-present` | default CPU named; in-archive composition unobserved | release-by-tag HTTP 200 at `2026-12-08T10:55:20Z`; asset `uploaded`; not draft; not prerelease; `immutable` false; `updatedAt` `2026-11-13T17:49:35Z` is after `publishedAt` `2026-11-13T09:36:22Z` | newer policy only; not selected | passed |
| `v1.31.0` predecessor baseline | release `407504198`; tag commit `402979ac1bef89dcd55add41eaa7277c407599eb`; target `rel-1.31.0` is not a SHA | asset `623887596`, `onnxruntime-linux-x64-1.31.0.tgz` | 11408003 | `sha256:cc5c72baf5ae5c8238a6841f0897227be2d02826b9cf98eaf02fdefaeeb03a57`, status `official-digest-present` | default CPU named; in-archive composition unobserved | release-by-tag HTTP 200 at `2026-12-08T10:55:21Z`; asset `uploaded`; not draft; not prerelease; `immutable` false | predecessor notes only; not a second replacement | passed |

GPU archives in each release stay unselected: `onnxruntime-linux-x64-gpu_cuda12-1.31.1.tgz` (`679207977`), `onnxruntime-linux-x64-gpu_cuda13-1.31.1.tgz` (`679208494`), `onnxruntime-linux-x64-gpu_cuda12-1.32.0.tgz` (`743056310`), `onnxruntime-linux-x64-gpu_cuda13-1.32.0.tgz` (`743069281`), `onnxruntime-linux-x64-gpu_cuda12-1.31.0.tgz` (`623887975`), and `onnxruntime-linux-x64-gpu_cuda13-1.31.0.tgz` (`623887024`).

- Releases analyzed: `3`
- Maximum allowed: `5`
- Landscape digest: `41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1`

Release-by-tag response observations, bodies not retained:

| Tag | Bytes | SHA-256 | Retrieved |
|---|---:|---|---|
| `v1.31.1` | 18112 | `c3f634f3931ecc7fbc1a75eae93321e42908bf767787713d8cbdbff332b39ecd` | `2026-12-08T10:48:56Z` |
| `v1.32.0` | 56338 | `8c8d359698bfb10ada132fb98686d8ecb1ecdccad523589291f32aaba398722e` | `2026-12-08T10:55:20Z` |
| `v1.31.0` | 44963 | `d44b1da83e40ded118077c54598fe7b381c1d0d903b790f2c25de5f3d115916b` | `2026-12-08T10:55:21Z` |

Each git tag object type is `commit`. Each tag-ref response is 353 bytes and HTTP 200.

## 4. Compatibility Evidence

The official compatibility page, retrieved `2026-12-08T10:51:52Z`, HTTP 200, 45522 bytes, SHA-256 `f51ef3def402ee64ed398c4243999e134c03e95975d5067c170d1610d0f90b8a`, states that newer ONNX Runtime versions support models that worked with prior versions, and that all versions support ONNX opset 7 and higher. The antecedent is unmet: this SmolLM3 graph has never been shown to work. The version table's newest row is ONNX Runtime 1.20, ONNX 1.16.1, opset 21, IR 10. v1.31.1 and v1.32.0 are absent from that table.

The v1.32.0 release notes state ONNX 1.23.2 and opset 28 support for named operators. They do not state an IR version. That note is not this graph's operator list, and it is not a basis for inferring the v1.31.1 maximum opset.

| Runtime | Backward-policy evidence | ONNX/opset/IR | CPU provider | Quantized operator evidence | Graph-specific evidence | Load proof status | Classification |
|---|---|---|---|---|---|---|---|
| `v1.31.1` | stated policy; antecedent unmet | table omits the release; floor is opset 7 | default CPU named; archive members unobserved | patch preserves the v1.31.0 CPU QMoE notes; graph operators unresolved | opset, quantization operators, and external-data path unresolved | unobserved | `same-pin-plausible-load-unobserved` |
| `v1.32.0` | stated policy; antecedent unmet | note states ONNX 1.23.2 and opset 28 for named operators; IR unlisted | default CPU named; archive members unobserved | release-note CPU QMoE; not this graph's operators | same unresolved graph fields | unobserved | `newer-policy-only-load-unobserved` |
| `v1.31.0` | stated policy; antecedent unmet | table omits the release; floor is opset 7 | default CPU named; archive members unobserved | CPU QMoE and QBit notes; not this graph's operators | same unresolved graph fields | unobserved | `predecessor-not-selected` |

Execution-provider index, HTTP 200, states the default CPU provider and names `CPUExecutionProvider`. The guessed CPU provider page returned HTTP 404 and establishes nothing. The install page has the heading `Install ONNX Runtime CPU`. The string `CPUExecutionProvider` is absent there. GPU packages on that page require CUDA and cuDNN. The operator-kernel index newest pinned row is 1.20. It has no 1.31 or 1.32 row. The mutable main kernel document was not used as authority. The quantization guide describes `MatMulNBits` as quantizer output. Graph use of `MatMulNBits` is `unobserved`.

None of the three releases is `load-verified`. A newer runtime remains subject to future graph inspection and no-Run load proof.

## 5. Path A: Wait for Exact Runtime Restoration

- Decision value: `wait-for-exact-runtime-restoration`
- Official restoration evidence: release-by-tag HTTP 200; tag commit matches `6af1a932e2286d5c58166085d24c68783033edee`; CPU archive name, size `11413655`, and official digest match the sealed archive; asset state `uploaded`
- `restorationObserved`: true
- `furtherWaitingRequired`: false
- Recheck trigger: `stop-unless-tag-commit-name-size-and-digest-match`
- Identity stability: `commit-name-size-digest-match`
- Delay risk: `release-mutable-but-asset-present`
- Mandatory failures: none
- Weighted score: `85`
- Eligible: true

The release object is not marked immutable. The path requires the digest match. The artifact is identified. Mutability is a durability residual and a recheck stop condition. The path does not reuse the failed Track 12G checkpoint or a runtime copy from age-managed storage.

The verdict token preserves the exact v1.31.1 identity. `WAIT FOR EXACT RUNTIME RESTORATION` is the sealed decision-token name. The restoration trigger has already fired, so `furtherWaitingRequired` is false. The next step is official source-authority confirmation, not passive waiting. It does not open another idle wait. No sixth verdict was added.

## 6. Path B: Qualify New Runtime for SmolLM3

- Proposed exact runtime: `v1.32.0`
- Selected: no. `selectedRuntime` stays `not-selected`. `runtimeQualificationAuthorized` stays false
- Asset available now: true
- Compatibility classification: `newer-policy-only-load-unobserved`
- Qualification scope: `new-contract-graph-inspection-and-no-run-load`
- Security-boundary change: `adapter-soname-and-dependency-closure`
- Mandatory failures: none
- Weighted score: `54`
- Eligible: true

Binding for the one considered replacement, which is not the selected runtime:

| Binding | Observed |
|---|---|
| Tag and release identity | `v1.32.0`; release `443959689`; name `ONNX Runtime v1.32.0`; tag object type `commit`; tag commit `fab30a46491a40f5e4c968b80e8a59acbbb91b53`; `target_commitish` `rel-1.32.0` is a branch name; created `2026-11-13T06:12:11Z`; published `2026-11-13T09:36:22Z`; updated `2026-11-13T17:49:35Z`; draft false; prerelease false; immutable false |
| Linux x64 CPU archive | asset `743056229`; `onnxruntime-linux-x64-1.32.0.tgz`; content type `application/x-compressed`; state `uploaded`; created `2026-11-13T09:27:08Z`; updated `2026-11-13T09:27:09Z` |
| Size and official digest | 13425244 bytes; `sha256:bb169b7e374731730d2ae406fb39de7be4b315f413a9132efe896261c31bb503`; status `official-digest-present`; not compared to the sealed v1.31.1 digest |
| CPUExecutionProvider composition | execution-provider index names `CPUExecutionProvider` and the default CPU provider; archive member composition unobserved; CUDA and cuDNN are required for the GPU packages, which stay unselected |
| ONNX, IR, and opset | release notes state ONNX 1.23.2 and opset 28 for named operators; IR unstated; compatibility table does not list 1.32.0; policy antecedent unmet |
| Quantized operators and external data | release notes name CPU QMoE; graph quantization operators unresolved; external-data path behavior unresolved; `MatMulNBits` graph use unobserved |
| Dependency and isolation | a later qualification would change the adapter pin, the expected library identity, and the dependency closure; current isolation profile stays `linux-bwrap-systemd-v1`; this session does not install a runtime |
| Expected qualification work | a new runtime contract, graph inspection, and no-Run load proof, then a later acquisition plan that this session does not create |
| Residual no-Run proof | load proof stays `unobserved`; graph opset, quantization operators, and external-data path behavior stay unresolved; load compatibility is not verified |

`v1.31.0` is the predecessor named by the v1.31.1 notes. It is not a second Path B candidate.

## 7. Path C: Reopen Candidate Discovery

- Reusable infrastructure: harness, response contract, isolation profile, and corpus
- Candidate-specific evidence discarded: SmolLM3 inventory, template, rendering protocol, and acquisition plans
- Discovery scope required: a new session, no named successor, no download
- Discovery performed: false
- Time to candidate evidence: discovery before any acquisition
- Mandatory failures: none
- Weighted score: `16`
- Eligible: true

Path C is the discovery decision. It does not replace the candidate inside this session.

## 8. Deterministic Comparison

| Criterion | Weight | Path A | Path B | Path C | Evidence |
|---|---:|---:|---:|---:|---|
| Time to six-run schema evidence | 25 | 18 | 11 | 4 | restored exact contract; qualify a different official runtime; reopen discovery |
| Official artifact availability | 20 | 20 | 16 | 2 | exact digest match and uploaded; official digest present and uploaded; no current artifact for a new pairing |
| Compatibility confidence | 20 | 14 | 8 | 3 | same pin, plausible, load unobserved; newer policy only, load unobserved; no pairing |
| Reuse of SmolLM3 evidence | 15 | 15 | 11 | 4 | candidate and runtime contract; candidate without the runtime contract; infrastructure only |
| Security-boundary stability | 10 | 10 | 4 | 2 | same archive digest; new runtime boundary; unknown future pairing |
| Qualification cost | 10 | 8 | 4 | 1 | reseal the existing contract; new-runtime qualification; full discovery |
| **Total** | **100** | **85** | **54** | **16** | path scores; candidate `weightedScore` stays null |

- Mandatory-failure override applied: false
- Tie rule: higher total wins; equal totals break on official-artifact availability, then compatibility confidence, then preserved-exact before a new runtime before discovery; a mandatory failure removes a path before scoring
- Tie observed: false
- Comparison digest: `dbba30fd7ab81d8651cbfb9f4f364677f90be9d25b92f23718b209dcb758a01e`

The seven narrative criteria are recorded and are not a second score:

| Stated criterion | Value |
|---|---|
| Time to candidate evidence | `restored-exact-runtime-is-shortest` |
| Official-source durability | `asset-digest-matches-release-not-immutable` |
| Qualification effort | `reseal-then-existing-no-run-sequence` |
| Security-boundary change | `none-for-selected-path` |
| Evidence reuse | `candidate-and-runtime-contract-retained` |
| Acquisition dead-end risk | `route-preflight-can-still-fail-identity-matches` |
| Shortest safe path to the six-run screen | `preserve-v1.31.1` |

`mutabilityDisposition` is `release-object-is-not-marked-immutable-path-requires-digest-match`.

Checked mandatory conditions, all false for every path: unofficial mirror, mutable or unidentified artifact, unbounded build from source, candidate replacement without a discovery decision, payload transfer during Track 12I, unsupported custom operators, execution provider outside CPU authority, failed-checkpoint reuse, historical-runtime reuse, and skipping graph inspection or no-Run qualification.

## 9. Architecture Decision

- Final decision: `wait-for-exact-runtime-restoration`
- Final verdict: `WAIT FOR EXACT RUNTIME RESTORATION`
- Selected exact runtime: `not-selected`
- Preserved runtime identity: `v1.31.1`
- Considered replacement, not selected: `v1.32.0`
- Decision digest: `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090`
- Decision-record review status: `pending-principal-architect-review`
- Acceptance status: `accepted-by-principal-systems-architect`
- Acquisition authorized: `false`
- Transfer authorized: `false`
- Execution authorized: `false`
- `runtimeQualificationAuthorized`: false
- `acquisitionPlanCreated`: false

Rationale: the 2026-12-08 release-by-tag response for v1.31.1 is HTTP 200. The git tag points at commit `6af1a932e2286d5c58166085d24c68783033edee`. Asset `onnxruntime-linux-x64-1.31.1.tgz` is uploaded, 11413655 bytes, and its official digest matches the sealed archive digest. Track 12H remains the 404 observation and is not rewritten. Preserving that exact runtime is the shortest safe path. v1.32.0 is an exact official alternative, and its newer opset note is not graph-specific load proof. Reopening discovery discards the pinned SmolLM3 evidence. The restoration trigger has fired, so the next session confirms source authority.

## 10. Next Session

- Session ID: `future-v1311-source-authority-confirmation`
- Mission: confirm the restored ONNX Runtime v1.31.1 release identity and seal source authority without transfer
- Authority boundary: metadata confirmation only; no plan, no transfer, no load, and no Run
- Acceptance criteria:
  - release-by-tag HTTP 200
  - tag commit `6af1a932e2286d5c58166085d24c68783033edee`
  - CPU archive name, size, and digest match
  - asset uploaded, not draft, not prerelease
  - zero payload and no range request
  - Track 12H records unchanged
  - failed checkpoint remains non-approvable
- Operator checkpoints:
  - no operator approval in that confirmation
  - stop if any identity field diverges
  - stop if the CPU archive is absent or duplicated
- Required before the six-run response-contract screen: restored v1.31.1 source-authority confirmation; replacement acquisition-plan update or source-authority binding; operator checkpoint and approval; attempt ID; fresh runtime and candidate transfer; byte verification; graph inspection; no-Run load proof; sealing and promotion; candidate-neutral screen readiness; the mandatory six-run screen
- Deferred until the six-run screen passes: weighted candidate scoring; full semantic evaluation; calibration changes; comparison selection; integration; shadow mode; production use
- The next session does not qualify a replacement runtime
- Acquisition and no-Run proof are prerequisites to reaching the six-run screen

## 11. Implementation Phases

| Task | Result | Evidence | Status |
|---|---|---|---|
| Baseline | Track 12H recomputed and unchanged | section 1 digests; review validator exit 0 | passed |
| Runtime landscape | three exact releases sealed | landscape digest `41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1` | passed |
| Compatibility | policy, table, notes, and load proof separated | section 4; no release is load-verified | passed |
| Path A | exact archive observed; token preserved | score 85; `furtherWaitingRequired` false | passed |
| Paths B and C | one replacement considered; discovery not opened | scores 54 and 16; both eligible | passed |
| Decision sealing | one decision sealed | decision digest `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090` | passed |
| Verification | gates in section 14 | pytest 1141 passed; validators exit 0 | passed |
| Handoff | this record returned before the outcome commit | review remains pending | passed |

## 12. Deviations

| ID | Task | Condition | Authority impact | Decision | Approval | Resolution |
|---|---|---|---|---|---|---|
| none | all | the specification's decision set was used as written | none | `wait-for-exact-runtime-restoration` | not-required | closed |

The 2026-12-08 HTTP 200 observation is evidence inside Path A. `restorationObserved` true and `furtherWaitingRequired` false record that the restoration trigger has fired. They do not add a decision value.

The acceptance corrects the earlier description of deferred work in this record. Acquisition, transfer, graph inspection, and no-Run load proof are prerequisites to reaching the six-run screen. The sealed decision digest stays `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090`. The decision record's `deferredUntilSixRunScreen` field stays inside that digest and is not the accepted classification.

## 13. Files Changed

| Path | Purpose | Allowed | Notes |
|---|---|---|---|
| `docs/specs/intelligence-track-12i.md` | authoritative plan | yes | unchanged this session |
| `docs/execution-records/intelligence-track-12i.md` | live session record | yes | this file |
| `docs/architecture/smollm3-runtime-path-decision.md` | architecture note | yes | acceptance linked; decision record stays pending |
| `docs/provenance/track12i-runtime-path-decision.md` | session note | yes | not an acceptance record |
| `schemas/runtime-landscape.schema.json` | closed landscape schema | yes | const schema |
| `schemas/runtime-path-decision.schema.json` | closed decision schema | yes | const schema |
| `candidates/authorization/smollm3-runtime-landscape.json` | sealed landscape | yes | canonical JSON |
| `candidates/authorization/smollm3-runtime-path-decision.json` | sealed decision | yes | canonical JSON |
| `src/patchpilot_intelligence_evals/runtime_path_decision.py` | builder and validators | yes | no network and no Run |
| `tests/test_runtime_path_decision.py` | focused tests | yes | eight tests |
| `src/patchpilot_intelligence_evals/schemas.py` | schema registration | yes | landscape, decision, and review |
| `src/patchpilot_intelligence_evals/cli.py` | command registration | yes | inside the network guard |
| `.github/workflows/validate.yml` | Repository Contracts step | yes | landscape, decision, and review |
| `tests/test_workflows.py` | workflow order | yes | commands stay before workflow policy |
| `tests/test_repository.py` | docs and command list | yes | relative links |
| `README.md` | command list and session paragraph | yes | acceptance recorded |
| `AGENTS.md` | acceptance rule | yes | Track 12I acceptance bullet |
| `docs/provenance/track12i-implementation-review.md` | acceptance narrative | yes | review digest from `review_digest` |
| `schemas/track12i-implementation-review.schema.json` | closed review schema | yes | generated from the sealed review |
| `candidates/authorization/track12i-implementation-review.json` | sealed acceptance | yes | canonical JSON |
| `src/patchpilot_intelligence_evals/track12i_implementation_review.py` | review builder | yes | digest from `review_digest` |
| `src/patchpilot_intelligence_evals/track12i_review_cli.py` | review command | yes | no network and no Run |
| `tests/test_track12i_implementation_review.py` | review tests | yes | scores copied from the comparison record |
| `pyproject.toml`, `uv.lock` | dependencies | yes | unchanged |

Historical Track 12D through Track 12H records were not modified.

## 14. Verification Gate

| Check | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| Frozen sync | 0 | passed | 17 packages | `uv sync --frozen` |
| Ruff format | 0 | passed | 736 files | `ruff format --check .` |
| Ruff lint | 0 | passed | all checks passed | `ruff check .` |
| strict mypy | 0 | passed | 478 source files | `mypy src tests` |
| complete pytest | 0 | passed | 1141 passed in 702.32s | includes the eight Track 12I tests and the previously merged validator tests |
| Track 12H review | 0 | passed | review digest `eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd` | status `ok`; verdict `RUNTIME ASSET OFFICIALLY UNAVAILABLE` |
| Track 12I landscape | 0 | passed | landscape digest `41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1` | 3 releases; payload bytes 0 |
| Track 12I decision | 0 | passed | decision digest `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090` | verdict `WAIT FOR EXACT RUNTIME RESTORATION`; `selectedRuntime` `not-selected` |
| Focused decision tests | 0 | passed | 8 tests inside the 1141 | restored identity, classification, mandatory failure, ties, one-runtime maximum, frozen authority, validators |
| Corpus validation | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`; 24 cases | explicit `corpus-validation` |
| Baseline, fixtures, comparison, calibration | 0 | passed | covered by the 1141 pytest run | not replayed as a second `validate.yml` process |
| Workflow policy | 0 | passed | 3 workflows; 5 pinned actions | `productionReady` false; ruleset `not-applied` |
| Dependency files | 0 | passed | empty diff | `pyproject.toml` and `uv.lock` |
| Docs and links | 0 | passed | `test_relative_links_resolve` after this record's final text | this record has no Markdown links |
| Prohibited-artifact scan | 0 | passed | `payload_matches` 0 | exact basename scan; no `.onnx`, `.onnx_data`, `tokenizer.json`, `tokenizer.model`, or `onnxruntime-linux-x64-*.tgz` |
| git diff --check | 0 | passed | clean after this record's final text | whitespace check exited 0 |
| Historical mutation | 0 | passed | `historical_diffs` 0 | Track 12D through Track 12H paths absent from `git diff` |

The first payload scan in the combined gate used the name `python` and did not run. The recorded scan uses `python3` and found zero matches. `git diff --check` on the pre-record tree exited 0. A second `validate.yml` replay of every Repository Contracts step was not run outside pytest. The complete pytest run is the evidence that those validator tests still pass.

The table above is the implementation-session gate. The review-session gate is below.

## Review-session verification

| Check | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| Frozen sync | 0 | passed | 17 packages | `uv sync --frozen` |
| Ruff format | 0 | passed | 740 files | `ruff format --check .` |
| Ruff lint | 0 | passed | all checks passed | `ruff check .` |
| strict mypy | 0 | passed | 481 source files | `mypy src tests` |
| complete pytest | 0 | passed | 1142 tests, command elapsed 701.29s | includes the Track 12I review test and the merged validator tests |
| Track 12I landscape | 0 | passed | landscape digest `41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1` | 3 releases; payload bytes 0 |
| Track 12I decision | 0 | passed | decision digest `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090` | verdict `WAIT FOR EXACT RUNTIME RESTORATION`; `selectedRuntime` `not-selected` |
| Track 12I review | 0 | passed | review digest `aa42c4714a2f6c9a038885c1aaabe2aeda0d5a4902f2ab74fe3129761b9a3d18` | status `ok`; `furtherWaitingRequired` false; `restorationObserved` true |
| Track 12H review | 0 | passed | review digest `eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd` | verdict `RUNTIME ASSET OFFICIALLY UNAVAILABLE` |
| Corpus validation | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`; 24 cases | explicit `corpus-validation` |
| Baseline evaluation | 0 | passed | explicit `baseline-evaluation` | no output file written |
| Fixture, comparison, and calibration | 0 | passed | inside the 1142 pytest run | a second candidate-execution process was not started |
| Workflow policy | 0 | passed | 3 workflows; 5 pinned actions | `productionReady` false; ruleset `not-applied` |
| Dependency architecture policy | 0 | passed | 19 packages; denied 0 | `productionReady` false |
| Dependency files | 0 | passed | empty diff | `pyproject.toml` and `uv.lock` |
| Docs and links | 0 | passed | `test_relative_links_resolve` inside the 1142 | acceptance links resolve |
| Prohibited-artifact scan | 0 | passed | `payload_matches` 0 | exact basename scan |
| git diff --check | 0 | passed | clean | whitespace check exited 0 |
| Historical mutation | 0 | passed | `historical_diffs` 0 | Track 12A through Track 12H paths absent from `git diff` |
| Live metadata request | 0 | passed | not repeated | this review reads sealed records |
| Attempt, root, graph, session, Run | absent | passed | attempt `not-issued`; payload bytes 0 | no operator approval issued |

## 15. Scope and Mutation Proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Runtime/candidate payload saved | 0 | 0 accepted bytes; tracked payload scan empty | passed |
| Live bounded range request | false | `boundedRangeRequestPerformed` false | passed |
| Attempt/root created | false | `attemptId` `not-issued`; no root | passed |
| Graph/session/Run | false | all three false | passed |
| Dependency change | false | lockfile diff empty | passed |
| Historical mutation | false | no Track 12D–12H path in the diff; `historicalRecordsModified` false | passed |
| Operator approval | not-issued | `not-issued` | passed |
| Production authority | false | `productionReady` false; `selectionOutcome` `no-selection` | passed |

## 16. Independent Verification

- Verifier: fresh read-only reviewer `2e27ee46-4091-4259-9edd-e54410833f3e`. This verifier did not implement Track 12I and did not write this subsection.
- Independent: true
- Fingerprints before verification, recomputed at the end with the same three hashes:
  - `git status --short --branch` SHA-256 `62cde892bb58d704d29e4114d862126a1e1d3f0d5c7424b5e9cbfb89622947c9`, 663 bytes
  - `git diff HEAD` SHA-256 `4cac4411ea1a1fc394e880449992a4eecc6c112722c911851cfc923e014a83f1`, 10186 bytes
  - untracked inventory SHA-256 `b4dfce6b2fb878dbb2903175d261ec690b3835b50a74f790b705983348927b73`, 8 files
- Recomputed landscape digest `41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1`. The landscape file matched `seal_landscape()`.
- Recomputed decision digest `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090`. The decision file matched `seal_decision()`.
- Recomputed comparison digest `dbba30fd7ab81d8651cbfb9f4f364677f90be9d25b92f23718b209dcb758a01e`.
- Recomputed Track 12H metadata, route-policy, source-authority, checkpoint-disposition, and review digests. They match section 1. The Track 12G checkpoint stays non-approvable and non-reusable. `runtimeSourceAuthoritySealed` stays false.
- Confirmed frozen authority, zero payload, no range request, no attempt, no graph load, no model session, and no Run.
- Confirmed `pyproject.toml` and `uv.lock` have no diff against `HEAD`.
- Project files were unchanged during verification. This subsection was written after those fingerprints matched.
- Blocking findings: none
- Result: `pass`

The block above is the implementation-session verifier. The review-session verifier is below.

- Verifier: fresh read-only reviewer `3e35ae2b-6b05-4717-bd5d-5052f81d0a55`. This verifier did not implement Track 12I and did not write this review.
- Independent: true
- Fingerprints before verification, recomputed at the end with the same three hashes:
  - `git status --short --branch` SHA-256 `999324795ec7c094eb20d2b3cd87e52a8d1201110c7e4fb11ea17ee812353c86`, 1078 bytes
  - `git diff HEAD` SHA-256 `3cd1d6621dc77fd89cfdf3196c5b32bdf779f0431b5afa3a0bff4f11c3d77f2b`, 64440 bytes
  - untracked inventory SHA-256 `cec8d575d0fb3cd1e19fd6d64036a51b2b07386f069592ccd5b389f1e0bd50ea`, 14 files
- Recomputed landscape digest `41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1`. The landscape file matched `seal_landscape()`.
- Recomputed comparison digest `dbba30fd7ab81d8651cbfb9f4f364677f90be9d25b92f23718b209dcb758a01e`. Criterion scores were copied from the sealed comparison record.
- Recomputed decision digest `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090`. The decision file matched `seal_decision()`.
- Recomputed review digest `aa42c4714a2f6c9a038885c1aaabe2aeda0d5a4902f2ab74fe3129761b9a3d18` through `review_digest`. The review file matched `build_track12i_implementation_review()`.
- Confirmed the restored v1.31.1 release and asset identity, and that the official digest matches the sealed archive.
- Confirmed Track 12H remains historically unchanged. Its review digest remains `eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd`.
- Confirmed the replacement runtime remains unselected, compatibility remains unverified, and the next Session is metadata confirmation only.
- Confirmed frozen authority, zero payload, no range request, no attempt, no graph load, no model session, and no Run.
- Confirmed `pyproject.toml` and `uv.lock` have no diff against `HEAD`.
- Project files were unchanged during verification. This subsection was written after those fingerprints matched.
- Blocking findings: none
- Result: `pass`

## 17. Principal Architect Review

- Review date: `2026-12-08`
- Review authority: PatchPilot Principal Systems Architect
- Review status: `accepted-by-principal-systems-architect`
- Session: `intelligence-track-12i`
- Verdict: `WAIT FOR EXACT RUNTIME RESTORATION`
- Runtime path decision: `wait-for-exact-runtime-restoration`
- `restorationObserved`: true
- `furtherWaitingRequired`: false
- Preserved runtime: `v1.31.1`
- Selected replacement runtime: `not-selected`
- `runtimeQualificationAuthorized`: false
- Corrections: the execution record now separates work required before the six-run screen from work deferred until that screen passes. Acquisition and no-Run proof are prerequisites to reaching the six-run screen. The landscape and path-decision records stay unchanged. Their `reviewStatus` stays `pending-principal-architect-review`.
- Canonical review digest: `aa42c4714a2f6c9a038885c1aaabe2aeda0d5a4902f2ab74fe3129761b9a3d18`
- Review evidence: acceptance record [track12i-implementation-review.json](../../candidates/authorization/track12i-implementation-review.json), produced by `review_digest`. The narrative is [track12i-implementation-review.md](../provenance/track12i-implementation-review.md).
- Operator approval: `not-issued`
- Attempt ID: `not-issued`
- Payload transfer authorized: false
- Acquisition authorized: false
- Payload body bytes accepted: 0
- Bounded-range request: false
- Graph loaded: false
- Model session created: false
- `Run` invoked: false
- Candidate `weightedScore`: null
- `selectionOutcome`: `no-selection`
- Post-merge: `pending`

The decision digest in section 9 is not this review digest. `WAIT FOR EXACT RUNTIME RESTORATION` is the sealed decision-token name.

## 18. Final Authority State

```text
runtimePathDecision: wait-for-exact-runtime-restoration
verdict: WAIT FOR EXACT RUNTIME RESTORATION
selectedRuntime: not-selected
preservedRuntime: v1.31.1
replacementConsidered: v1.32.0
runtimeQualificationAuthorized: false
restorationObserved: true
furtherWaitingRequired: false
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

## 19. Proposed Commit and PR

- Commit: `docs(evals): decide SmolLM3 runtime path`
- PR title: `Decide SmolLM3 runtime path`
- Summary: Preserve ONNX Runtime v1.31.1 for the pinned SmolLM3 q4 finalist. The 2026-12-08 official metadata shows the exact Linux x64 CPU archive restored, with the sealed name, size, and digest. v1.32.0 remains an unselected alternative. Candidate discovery stays closed. The next session confirms source authority. No transfer, attempt, load, or Run is authorized.
- Required checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review
- This session stops before that commit. No push, pull request, merge, publish, release, or deploy was performed.

## 20. Post-Merge

- PR/SHA/main sync/checks/final state: `pending`
