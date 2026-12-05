# Intelligence Track 12F Execution Record

## Record Status

- **Session:** Intelligence Track 12F
- **Specification:** `docs/specs/intelligence-track-12f.md`
- **Branch:** `feat/intelligence-track-12f-corrected-acquisition-plan`
- **Status:** `passed`
- **Final verdict:** `CORRECTED ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- **Principal Architect review:** `accepted`
- **Canonical review digest:** `27d11f04833bf9fd4c8f7c06604001bbfdb818f28e98b22844914a2b8bb97cc6`

Allowed states: `pending`, `passed`, `failed`, `blocked`, `withheld`, `not-applicable`, `superseded`.

## 1. Authority and Ancestry

| Evidence | Expected | Observed | Status |
|---|---|---|---|
| Repository root | `patchpilot-intelligence-evals` | `patchpilot-intelligence-evals` | passed |
| Main synchronized before branch | true | `HEAD^` equals `origin/main` | passed |
| Authority commit parent equals origin/main | true | `a641cfe9fdeee0d35da4611b55a3b04e2f90867b` | passed |
| Track 12E merged | true | `a1ed143` is an ancestor of `origin/main` | passed |
| Track 12D plan digest | `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` | `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` | passed |
| Track 12D checkpoint digest | `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240` | `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240` | passed |
| Track 12D review digest | `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199` | `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199` | passed |
| Track 12E checkpoint digest | `2d712d15ef091510f885b4f93d6c10225d5f9aa04aa7fd979d2be6b483b80550` | `2d712d15ef091510f885b4f93d6c10225d5f9aa04aa7fd979d2be6b483b80550` | passed |
| Track 12E review digest | `104fb65939e57d31c3c8326b1e6df534974cf173ec5a5e49aafac11dd1f6fe92` | `104fb65939e57d31c3c8326b1e6df534974cf173ec5a5e49aafac11dd1f6fe92` | passed |
| Dependency/lockfile baseline | unchanged | `pyproject.toml` and `uv.lock` have no diff | passed |

Authority commit is `5f6c626e14e55728a3c9e1a60824c93d552d866c`. Historical Track 12D and Track 12E records and modules have an empty diff.

## 2. Accepted Alignment Findings

| Finding | Track 12F treatment | Evidence | Status |
|---|---|---|---|
| Preserve core safety controls | required | Frozen authority remains `not-issued` / false / `no-selection` | passed |
| Consolidate route/integrity/state/plan correction | in one Session | One replacement plan and checkpoint | passed |
| Avoid new narrative-only schema machinery | required | Four closed schemas bound to sealed records | passed |
| Keep acquisition execution separate | required | No transfer, attempt, root, load, session, or Run | passed |
| Defer prompt/scorer/corpus work | required | Corpus and baseline validators unchanged in result | passed |
| Parameterize candidate and host bindings | required | New modules load sealed records; host constants are absent | passed |

## 3. Retention and Tmpfiles Evidence

- Applicable `/var/tmp` rule: `q /var/tmp 1777 root root 30d` in `/usr/lib/tmpfiles.d/tmp.conf`. Unrelated `systemd-private` rules remain. No PatchPilot exclusion is present.
- Cleanup timer: `systemd-tmpfiles-clean.timer` is `active`. Last trigger `Sat 2026-12-05 08:20:14 CST`. Next trigger `Sun 2026-12-06 08:20:14 CST`.
- Earliest relevant eligibility date: `2026-12-16` for the operator-reported aggregate of 24 of 40 retained files whose timestamps are not newer than `2026-11-20`.
- Runtime/evidence exposed: the retained runtime remains under age-based `/var/tmp` cleanup. It is not the runtime selected by this plan.
- Existing host protection: none for the retained tree. This session did not add one.
- Retention decision: seal the plan against a later fresh digest-identical runtime. The `/var/tmp` copy is residual evidence, not a required input and not mounted.
- Plan sealing blocked: `false`
- Files touched/moved/chmodded: `none`

Per-file classification of those 24 files was not available. This session did not stat the retained artifacts.

## 4. Eight-File Zero-Body Route Evidence

| Path | Class | Initial identity | Status chain | Terminal host | Terminal status | Length | Range | Path preserved | Body bytes | Result |
|---|---|---|---|---|---:|---:|---|---|---:|---|
| `onnx/model_q4.onnx` | LFS payload | `huggingface.co`, query absent | `302,200` | `us.aws.cdn.hf.co` | 200 | 300,023 | `bytes` | origin yes; terminal object id | 0 | passed |
| `onnx/model_q4.onnx_data` | LFS payload | `huggingface.co`, query absent | `302,200` | `us.aws.cdn.hf.co` | 200 | 2,842,501,120 | `bytes` | origin yes; terminal object id | 0 | passed |
| `tokenizer.json` | LFS payload | `huggingface.co`, query absent | `302,200` | `us.aws.cdn.hf.co` | 200 | 11,574,059 | `bytes` | origin yes; terminal object id | 0 | passed |
| `tokenizer_config.json` | Git metadata | `huggingface.co`, query absent | `307,200` | `huggingface.co` | 200 | 56,919 | `bytes` | repository, revision, and artifact | 0 | passed |
| `chat_template.jinja` | Git metadata | `huggingface.co`, query absent | `307,200` | `huggingface.co` | 200 | 5,575 | `bytes` | repository, revision, and artifact | 0 | passed |
| `config.json` | Git metadata | `huggingface.co`, query absent | `307,200` | `huggingface.co` | 200 | 2,056 | `bytes` | repository, revision, and artifact | 0 | passed |
| `special_tokens_map.json` | Git metadata | `huggingface.co`, query absent | `307,200` | `huggingface.co` | 200 | 289 | `bytes` | repository, revision, and artifact | 0 | passed |
| `generation_config.json` | Git metadata | `huggingface.co`, query absent | `307,200` | `huggingface.co` | 200 | 182 | `bytes` | repository, revision, and artifact | 0 | passed |

- Route-evidence digest: `6a530229aac48fba9ad0dccca566194ea914c1d8ad4f9596863d2e0468981204`
- Credentials/cookies used: `false`
- Signed query persisted: `false`
- Total accepted body bytes: `0`
- Method: `HEAD`
- LFS terminal query shape: `signed-redacted`
- Git terminal query shape: `non-credential-etag-binding`
- LFS linked identity: response ETag, equal to the terminal object id, and not the inventory upstream SHA-256
- Git linked identity: git object id

## 5. Route Policy

- URL normalization version: `route-normalization-1.0.0`
- Loop definition: `revisit-of-normalized-request-identity`
- Redirect limit: `1` for both sealed classes
- LFS route class sealed: `true`. Prefix `xet-bridge-us`, namespace `686d355da82c4fc93d31c5d2`, redirect `302`, terminal host `us.aws.cdn.hf.co`.
- Git metadata route class sealed: `true`. Prefix `api/resolve-cache/models`, same-host redirect `307`, terminal host `huggingface.co`.
- Route suffix-wide trust: `false`
- GET must revalidate before body acceptance: `true`

### Failure Codes

| Code | Defined | Tested | Notes |
|---|---|---|---|
| `redirect-loop` | true | passed | revisit of one normalized identity |
| `redirect-limit` | true | passed | more than one redirect |
| `route-class-mismatch` | true | passed | includes a redirect status outside the class |
| `unexpected-host` | true | passed | exact host equality; suffix rejected |
| `scheme-downgrade` | true | passed | `http` rejected |
| `path-identity-mismatch` | true | passed | artifact or object identity |
| `content-length-mismatch` | true | passed | length must equal inventory bytes |
| `terminal-status` | true | passed | terminal must be `200` |

## 6. Historical Integrity

| Control | Required | Observed/implemented | Status |
|---|---|---|---|
| Payload manifest unchanged | true | digest comparison implemented and tested | passed |
| Seal/journal/receipt manifest unchanged | true | evidence-identity comparison implemented and tested | passed |
| Historical candidate mounted | false | mount policy rejects a historical-candidate mount | passed |
| Historical runtime mounted read-only if reused | true | read-only only when reuse is selected; this plan does not select reuse | passed |
| Acquisition write authority over historical roots | false | writable historical authority is denied | passed |
| Cleanup confined to new attempt root | true | `..` and symlink escape are rejected | passed |
| Host write bits used as pass/fail | false | observation only | passed |
| Historical mutation | false | no chmod, move, rewrite, or delete | passed |

Policy digest: `161070c30798b093d4155c08b62c3432d99cdd40999c3e5179738c9b974b1268`.

## 7. Runtime Durability

- Decision: `fresh-digest-identical-runtime-required`
- Decision digest: `51ccf271307209a29cfffd88b0036dbd74372d30ab9ba1ca392e71005bbc133a`
- Runtime: `ONNX Runtime v1.31.1`
- Runtime attempt: `rp-c2fe1c88f694fc1e`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Durable location/protection evidence: `false`. Age cleanup is not controlled and no durable governed location is proven.
- Read-only mount policy: not proven, and not required because reuse was not selected
- Fresh runtime included later: `later-controlled-acquisition`. Not copied or acquired in this Session.
- Residual risk: the retained `/var/tmp` runtime can age out on or after `2026-12-16`. It is not an input to the sealed plan.
- Inputs: `packageIdentityMatches` true from the sealed Track 12E record, `closureMatches` true, `byteIdentityRemeasured` false, `proofRequiresMutationOrUnsupportedHostChange` true, `selectedForReuse` false.

## 8. State Machine Correction

- Pre-approval states defined: `planned`, `awaiting-operator-approval`, then `approved`, `approval-withheld`, `preflight-failed-before-approval`, or `retention-precondition-failed`
- `preflight-failed-before-approval` legal: `true` from `awaiting-operator-approval`
- Historical state meanings unchanged: `true`. The name `preflight-failed` is rejected by the new machine and remains only in the historical module.
- Transition tests: passed
- Attempt ID issued: `false`

Post-approval remains linear from `approved` through `promoted`. Transfer is not legal before approval.

## 9. Candidate-Neutral Parameterization

| Item | Prior issue | Correction | Status |
|---|---|---|---|
| Host paths | source constants | new modules contain no host path constant; records carry sealed policy | passed |
| Commit SHA | source constant | new modules contain no authority commit pin | passed |
| Delivery hosts | source constants | hosts come from the sealed route evidence | passed |
| Candidate identity | module binding | copied from the sealed historical plan | passed |
| Runtime attempt | ambiguous carryover | bound from the sealed Track 12E review; not selected for reuse | passed |
| Output location | source constant | record paths are validated inputs, not host roots | passed |

Historical Track 12D and Track 12E modules still contain their original constants. Changing them would rewrite historical validation.

## 10. Workflow Governance Read-Back

- Existing procedure found: `docs/operations/main-ruleset-procedure.md`
- Live ruleset identity observed: id `26864084`, name `Require validation`, enforcement `active`, updated `2026-11-11T16:37:48.525-06:00`
- Current index updated: `false`
- Historical records rewritten: `false`
- Required checks weakened: `false`
- Residual: `workflowGovernanceIndexUpdated` is false. Observed contexts are `Quality`, `Tests`, `Repository Contracts`, `Analyze`, and `Dependency Review`, plus an additional CodeQL context. That set does not match the procedure's intended slash-form names, so the index stays `not-applied`.

## 11. Old Plan Disposition

```text
planDigest: 908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0
dispositionDigest: 5e83a198d5bc39572f32259bae158b6ca4c8389f0dae40dd90f17b1aa97a3664
status: consumed
reusable: false
historicalRecordModified: false
```

The disposition record does not contain the replacement plan digest.

## 12. Replacement Plan and Checkpoint

- Plan schema/version: `corrected-acquisition-plan` / `1.0.0`
- Replacement plan digest: `5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0`
- Digest reproducible: `true`
- Material-change sensitivity: `true`
- Route-evidence digest bound: `6a530229aac48fba9ad0dccca566194ea914c1d8ad4f9596863d2e0468981204`
- Runtime decision bound: `fresh-digest-identical-runtime-required`
- Historical-integrity policy bound: `161070c30798b093d4155c08b62c3432d99cdd40999c3e5179738c9b974b1268`
- Machine-specific values excluded: `true`. No host path, actual free-byte observation, device id, signed query, or observation timestamp is in the plan digest.
- Checkpoint digest: `bbdcc137af2b461d401276d4379100d3d994c0ec7ab1355858b26e14034fd557`
- Checkpoint status: `awaiting-operator-approval`
- Operator approval: `not-issued`
- Attempt ID: `not-issued`
- Payload transfer authorized: `false`
- Actual free space: `pending`
- Proposed roots: `pending`

Validator result: `status` `ok`, disposition `corrected-acquisition-plan-sealed-awaiting-operator-approval`.

## 13. Implementation Phases

| Phase | Spec task | Status | Evidence |
|---|---|---|---|
| Authority/retention | Task 1 | passed | ancestry, digests, and read-only tmpfiles evidence |
| Route observation | Task 2 | passed | eight-file evidence digest |
| Route/state correction | Task 3 | passed | route tests and state tests |
| Historical integrity | Task 4 | passed | policy digest and integrity tests |
| Runtime/parameterization | Task 5 | passed | fresh-runtime decision |
| Replacement plan/checkpoint | Task 6 | passed | plan and checkpoint digests |
| Verification | Task 7 | passed | section 16 and section 18 |
| Architect handoff | Task 8 | passed | this record, before the outcome commit |

## 14. Deviations

| ID | Task | Condition | Authority impact | Scope impact | Decision | Approval | Resolution |
|---|---|---|---|---|---|---|---|
| D1 | Task 5 | Historical modules still contain their original host and commit constants | none | new modules are parameterized; historical modules stay sealed | retain historical constants | not requested | recorded |
| D2 | Task 5 | Live ruleset names do not match the intended slash-form index | none | index stays `not-applied` | residual only | not requested | recorded |
| D3 | Task 1 | Per-file classification of 24 retained files was not available | none | fresh runtime is the selected boundary | do not block sealing | not requested | recorded |
| D4 | Task 2 | LFS HEAD ETag is not the inventory upstream SHA-256 | none | byte digest remains a later transfer check | record the ETag as linked CDN identity | not requested | recorded |
| D5 | Task 2 | Git query class comes from key names; the value is not stored | none | shape is `non-credential-etag-binding` | do not persist the value | not requested | recorded |

## 15. Files Changed

| Path | Purpose | Allowed | Notes |
|---|---|---|---|
| `src/patchpilot_intelligence_evals/acquisition_route_policy.py` | route classes and loop rule | yes | new |
| `src/patchpilot_intelligence_evals/historical_integrity.py` | historical integrity controls | yes | new |
| `src/patchpilot_intelligence_evals/corrected_acquisition_plan.py` | replacement plan and checkpoint | yes | new |
| `src/patchpilot_intelligence_evals/cli.py` | one validation command | yes | inside the existing guard |
| `src/patchpilot_intelligence_evals/schemas.py` | four schema names | yes | closed const schemas |
| `tests/test_acquisition_route_policy.py` | route regressions | yes | new |
| `tests/test_historical_integrity.py` | integrity regressions | yes | new |
| `tests/test_corrected_acquisition_plan.py` | plan, state, and runtime tests | yes | new |
| `tests/test_repository.py` | command and document lists | yes | wiring |
| `tests/test_workflows.py` | contract order | yes | wiring |
| `schemas/acquisition-route-evidence.schema.json` | closed evidence schema | yes | generated |
| `schemas/corrected-acquisition-plan.schema.json` | closed plan schema | yes | generated |
| `schemas/corrected-operator-checkpoint.schema.json` | closed checkpoint schema | yes | generated |
| `schemas/historical-integrity-policy.schema.json` | closed policy schema | yes | generated |
| `candidates/authorization/acquisition-route-evidence.json` | zero-body evidence | yes | digest sealed |
| `candidates/authorization/historical-integrity-policy.json` | integrity policy | yes | digest sealed |
| `candidates/authorization/track12d-plan-disposition.json` | old plan consumed | yes | new record |
| `candidates/authorization/smollm3-runtime-durability.json` | runtime decision | yes | digest sealed |
| `candidates/authorization/smollm3-corrected-acquisition-plan.json` | replacement plan | yes | digest sealed |
| `candidates/authorization/corrected-acquisition-operator-checkpoint.json` | replacement checkpoint | yes | approval not issued |
| `docs/architecture/artifact-route-classes.md` | route class note | yes | new |
| `docs/architecture/historical-artifact-integrity.md` | integrity note | yes | new |
| `docs/operations/smollm3-corrected-acquisition-plan.md` | operator note | yes | new |
| `docs/provenance/track12f-corrected-plan.md` | session note | yes | new |
| `docs/provenance/track12f-implementation-review.md` | acceptance narrative | yes | review digest sealed |
| `candidates/authorization/track12f-implementation-review.json` | accepted review | yes | digest computed by `review_digest` |
| `schemas/track12f-implementation-review.schema.json` | closed review schema | yes | generated from the sealed review |
| `src/patchpilot_intelligence_evals/track12f_implementation_review.py` | review builder | yes | does not transfer or call Run |
| `src/patchpilot_intelligence_evals/track12f_review_cli.py` | review validator | yes | validation only |
| `tests/test_track12f_implementation_review.py` | review regressions | yes | new |
| `docs/execution-records/intelligence-track-12f.md` | this record | yes | evidence completed |
| `.github/workflows/validate.yml` | contract command | yes | validation only |
| `README.md` | command and Track 12F paragraph | yes | no historical rewrite |
| `AGENTS.md` | new Track 12F bullet | yes | Track 12E bullet unchanged |

## 16. Verification Gate

| Command/check | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| `uv sync --frozen` | 0 | passed | lockfile sync | unchanged dependencies |
| Ruff format/lint | 0 | passed | 703 files formatted; lint clean | `ruff format --check .` and `ruff check .` |
| strict mypy | 0 | passed | 463 source files | `mypy src tests` |
| complete pytest | 0 | passed | 1113 tests | all displayed results passed |
| Track 12E review | 0 | passed | historical review | contract step |
| Track 12F validators | 0 | passed | plan `5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0` | `corrected-acquisition-plan-validation` |
| all merged validators | 0 | passed | every repository-contracts `run` script | `FAILED_STEPS 0` |
| route policy tests | 0 | passed | included in pytest | revisit, classes, redaction |
| historical integrity tests | 0 | passed | included in pytest | manifests, mounts, cleanup |
| replacement digest/checkpoint tests | 0 | passed | included in pytest | reproducibility and sensitivity |
| corpus/baseline | 0 | passed | corpus digest `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c` | 24 cases |
| fixture/comparison/calibration | 0 | passed | calibration `not-approved` | fixture execution only |
| workflow/dependency policy | 0 | passed | both validators | checks not weakened |
| docs/relative links | 0 | passed | repository link test | four new documents included |
| prohibited-artifact scan | 0 | passed | no `tokenizer.json`, `.onnx`, or `.onnx_data` | `git ls-files` and worktree find |
| `git diff --check` | 0 | passed | no whitespace errors | before this record fill |
| working-tree inspection | 0 | passed | historical files absent from the diff | record fill follows the verifier snapshot |

## 17. Scope and Mutation Proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Payload body bytes accepted | 0 | 0 | passed |
| Root/attempt created | false | false | passed |
| Graph/session/Run | false | false | passed |
| Dependency/lockfile change | false | false | passed |
| Historical artifact changed | false | false | passed |
| Operator approval issued | false | false | passed |
| Candidate selected | false | false | passed |
| Production authority introduced | false | false | passed |

## 18. Independent Verification

- Verifier identity/class: fresh read-only reviewer; did not implement
- Independent from implementation: `true`
- Snapshot before/after: identical. `HEAD` `5f6c626e14e55728a3c9e1a60824c93d552d866c`, `origin/main` `a641cfe9fdeee0d35da4611b55a3b04e2f90867b`, tracked diff 7 files and 43 insertions, plus the untracked Track 12F set. No Track 12D or Track 12E path was present.
- Checks: focused route, integrity, and plan tests, exit 0, 16 passed; `corrected-acquisition-plan-validation`, exit 0
- Findings: none
- Result: `passed`
- Snapshot boundary: taken before this execution-record fill. The reviewer did not edit the tree.

This independent-review result is preserved. It predates the Principal Architect durable-review update and does not cover the implementation-review record. The final independent review must run after this execution-record and durable-review update.

## 19. Principal Architect Review

- Review date: `2026-12-05`
- Review authority: PatchPilot Principal Systems Architect
- Review status: `accepted-by-principal-systems-architect`
- Session: `intelligence-track-12f`
- Verdict: `CORRECTED ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- Disposition: `corrected-acquisition-plan-sealed-awaiting-operator-approval`
- Canonical review digest: `27d11f04833bf9fd4c8f7c06604001bbfdb818f28e98b22844914a2b8bb97cc6`
- Replacement plan schema / version: `corrected-acquisition-plan` / `1.0.0`
- Replacement plan digest: `5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0`
- Replacement checkpoint digest: `bbdcc137af2b461d401276d4379100d3d994c0ec7ab1355858b26e14034fd557`
- Route-evidence digest: `6a530229aac48fba9ad0dccca566194ea914c1d8ad4f9596863d2e0468981204`
- Historical-integrity-policy digest: `161070c30798b093d4155c08b62c3432d99cdd40999c3e5179738c9b974b1268`
- Runtime-durability digest: `51ccf271307209a29cfffd88b0036dbd74372d30ab9ba1ca392e71005bbc133a`
- Old-plan-disposition digest: `5e83a198d5bc39572f32259bae158b6ca4c8389f0dae40dd90f17b1aa97a3664`
- Corrections: none. The sealed plan, checkpoint, route evidence, integrity policy, runtime decision, and old-plan disposition were not rewritten.
- Evidence: [track12f-implementation-review.json](../../candidates/authorization/track12f-implementation-review.json) and [track12f-implementation-review.md](../provenance/track12f-implementation-review.md)

## 20. Final Authority State

```text
correctedPlanDisposition: corrected-acquisition-plan-sealed-awaiting-operator-approval
replacementPlanCreated: true
replacementPlanDigest: 5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0
oldPlanStatus: consumed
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

## 21. Proposed Outcome Commit and PR

- Proposed commit: `feat(evals): seal corrected SmolLM3 acquisition plan`
- Proposed PR title: `Seal corrected SmolLM3 acquisition plan`
- PR summary: Seal the corrected SmolLM3 q4 acquisition plan and checkpoint after zero-body route observation, without approving transfer or execution.
- Required checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review

The commit and pull request are not created in this Session.

## 22. Post-Merge Verification

- Merged PR: `pending`
- Merged SHA: `pending`
- Local main equals origin/main: `pending`
- Validation on merged SHA: `pending`
- CodeQL on merged SHA: `pending`
- Final state: `pending`

## 23. Post-Acceptance Verification

This section records the verification run after the implementation-review record was sealed. Section 16 remains the implementation-session table. Section 18 remains the implementation-session independent review. The final independent review must run after this execution-record and durable-review update.

| Command/check | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| `uv sync --frozen` | 0 | passed | lockfile sync | `pyproject.toml` and `uv.lock` unchanged |
| Ruff format/lint | 0 | passed | 707 files formatted; lint clean | `ruff format --check .` and `ruff check .` |
| strict mypy | 0 | passed | 466 source files | `mypy src tests` |
| complete pytest | 0 | passed | 1103 passed | `uv run pytest` |
| corrected plan validation | 0 | passed | plan `5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0` | old plan `consumed` |
| Track 12F implementation-review validation | 0 | passed | review `27d11f04833bf9fd4c8f7c06604001bbfdb818f28e98b22844914a2b8bb97cc6` | verdict sealed |
| Track 12E implementation-review validation | 0 | passed | historical review | `PREFLIGHT FAILED` unchanged |
| merged validators | 0 | passed | 216 direct workflow commands | failures 0 |
| fixture/comparison/calibration | 0 | passed | calibration `not-approved` | synthetic fixtures only |
| corpus validation | 0 | passed | corpus digest `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c` | 24 cases |
| workflow policy | 0 | passed | ruleset `not-applied` | checks not weakened |
| dependency policy | 0 | passed | `packageCount` 19, `deniedCount` 0 | lockfile unchanged |
| prohibited-artifact scan | 0 | passed | no tracked or worktree `tokenizer.json`, `.onnx`, or `.onnx_data` | `git ls-files` and worktree find |
| `git diff --check` | 0 | passed | no whitespace errors | includes this record |

The replacement plan digest, checkpoint digest, route-evidence digest, historical-integrity-policy digest, runtime-durability digest, and old-plan disposition digest remain the values in section 19. The old plan file status remains `awaiting-operator-approval`. The separate disposition remains `consumed` and non-reusable. No zero-body route observation was rerun. No payload byte was accepted. No root or attempt id was created. No graph was loaded. No session was created. Run was not invoked. No historical artifact was changed. No operator approval was issued.
