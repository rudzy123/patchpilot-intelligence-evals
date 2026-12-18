# Intelligence Track 12O Execution Record

- **Specification:** `docs/specs/intelligence-track-12o.md`
- **Branch:** `fix/intelligence-track-12o-inventory-canonicalization`
- **Status:** `passed`
- **Principal Architect review:** `accepted`
- **Final disposition:** `inventory-canonicalization-contract-corrected`
- **Canonical review digest:** `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`

States: `pending`, `passed`, `failed`, `blocked`, `withheld`, `not-applicable`, `superseded`. Do not claim success without observed evidence.

The implementation evidence below was observed on 2026-12-18. Principal Architect review is accepted. The canonical review digest is `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`, produced by `review_digest`. No outcome commit was created. Operational authority stays unchanged and withheld. Post-merge fields stay pending.

## 1. Authority baseline

| Evidence | Expected | Observed | Status |
|---|---|---|---|
| Authority commit parent equals origin/main | true | `HEAD` `bde3d4653a9099ec813b2651443b8e1d7366a24c` (`docs(spec): define Intelligence Track 12O`); `HEAD^` `f8945f46a963882f3c71e6ba99edd18d47c3642f` equals `origin/main` | passed |
| Track 12N review digest | `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35` | same digest from `track12n-implementation-review-validation` | passed |
| Track 12N plan/checkpoint | unchanged | plan `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`; checkpoint `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`; neither file is in the working-tree diff | passed |
| Track 12N attempt | consumed | `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`; state `transfer-rejected`; `attemptResumable` false | passed |
| Historical inventory gate | failed | review `inventoryVerificationGate` `failed`; `executorInventoryComparatorModified` false | passed |
| Track 12M ABI and runtime source | unchanged | ABI `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`; runtime source `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`; inventory `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`; rendering protocol `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd` | passed |
| Dependencies and lockfile | unchanged | `pyproject.toml` and `uv.lock` are absent from `git status` | passed |

The working tree was clean at that authority commit before the implementation edits.

## 2. Defect and invariant

- Original comparator location: `corrected_abi_execution.py` and the same block in `restored_source_execution.py`
- Original comparison behavior: `_regular_files` returned `sorted(root.rglob("*"))` and the executor required that sequence to equal the plan's original path list
- Corrected comparator location: `verify_candidate_inventory` and `verify_transferred_inventory` in `candidate_inventory_verification.py`
- Order-independent key-set closure: passed. Membership is set equality after duplicate rejection. Plan order, reverse order, shuffled order, and directory creation order produced one canonical evidence string
- Duplicate detection before mapping: passed. Names are accumulated in lists. A duplicate raises before a comparison dict or set is built
- Path normalization and collision handling: `check_relative_name`. Absolute paths, `..`, empty segments, NUL, backslash, and any string `posixpath.normpath` would change are rejected. Case-folded collisions are rejected and are not rewritten into one path
- Regular-file and link/escape safety: descriptor-relative `O_NOFOLLOW` inspection. Symlink directories are not opened. Hard links are rejected before a byte is read
- Exact size and SHA-256 policy: `fstat` size and a streaming SHA-256. `sha256` and `canonical-template-digest` must match `expectedLocalSha256`. `unavailable` requires that field to stay null. A supplied `localSha256` is local evidence
- Missing/extra error classification: `missing-path`, `unexpected-path`, and `inventory-mismatch` when both sides differ. The executor maps those codes onto the existing attempt taxonomy
- Canonical evidence serialization policy: `inventory_identity` sorts by exact relative path. Seal `candidateFiles` stay in plan iteration order because `canonical_dumps` does not sort arrays
- Historical digest preservation: passed. Sealed Track 12N plan, review, provenance, and execution record are not in the diff
- Correction contract digest: `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`
- Contract version: `candidate-inventory-canonicalization-1.0.0`
- Contract field `reviewStatus`: `pending-principal-architect-review`. That field stays inside the contract digest. The implementation review is accepted.
- Case-collision diagnostic: the deterministically sorted pair of conflicting paths. The failure code stays `case-collision`. Path normalization is unchanged.
- Executor integration: `corrected_abi_execution.py` and `restored_source_execution.py` both call `verify_transferred_inventory`. Neither file defines a second verifier.

## 3. Synthetic regression evidence

| Scenario | Expected | Observed | Status |
|---|---|---|---|
| Original plan order | pass | `inventory-membership-passed` and `complete-inventory-verification-passed` | passed |
| Reverse order | pass | same canonical evidence as plan order | passed |
| Shuffled order | pass | same canonical evidence; shuffle seed `20261218` | passed |
| Directory-walk order | pass | files created in reverse sorted order; canonical names are the sorted path list, which differs from plan order | passed |
| Stable canonical evidence | identical | one SHA-256 across those orders, equal to `inventory_identity` | passed |
| Duplicate expected path | reject | `duplicate-expected-path` before the tree is opened | passed |
| Duplicate observed path | reject | `duplicate-observed-path` from `reject_duplicate_paths` | passed |
| Missing path | reject | `missing-path` for `generation_config.json` | passed |
| Unexpected path | reject | `unexpected-path` for `README.md` | passed |
| Same-count substitution | reject | `inventory-mismatch` with both the missing and unexpected path | passed |
| Wrong size | reject | `size-mismatch`; membership stays passed | passed |
| Wrong SHA-256 | reject | `upstream-identity-mismatch`, `template-mismatch`, and `local-digest-mismatch` for the three identity classes | passed |
| Symlink and unsafe path | reject | live symlink, dangling symlink, and a directory symlink to an outside tree | passed |
| Nonregular file objects | reject | directory, FIFO, socket, and hard link rejected. Device node creation returned errno 1, `Operation not permitted`, and the test skipped | passed |
| Path normalization collision | reject | `//`, `/./`, `..`, absolute path, backslash, NUL, and `config.json`/`Config.json` | passed |
| Downstream seal/promotion on failure | prohibited | the continuation list stayed empty; `execute_attempt` reaches graph, seal, and promotion only after `_transfer_candidate` returns | passed |
| Historical attempt mutation | none | consumed attempt id remains the sealed value and is not a verifier input path | passed |

The eight SmolLM3 paths are the synthetic fixture's names. Payloads are small synthetic byte strings, not the preserved candidate files. A separate one-file `note.json` inventory, including a 70,000-byte stream, also passed. The reusable verifier does not contain `== 8` or `!= 8`.

## 4. Ordered tasks

| Task | Result | Evidence | Status |
|---|---|---|---|
| 1. Baseline | ancestry and sealed digests match section 1 | `git rev-parse` and Track 12N validator | passed |
| 2. Invariant proof | section 2 | `docs/architecture/candidate-inventory-canonicalization.md` | passed |
| 3. Bounded correction | both acquisition executors call `verify_transferred_inventory` | source review and tests | passed |
| 4. Synthetic regression | section 3 | `tests/test_candidate_inventory_verification.py` | passed |
| 5. Future attempt requirements | section 5 | contract fields `freshPlanRequired` and `freshOperatorCheckpointRequired` | passed |
| 6. Durable evidence | architecture, operations, README, and this record | relative links checked after this record | passed |
| 7. Verification | section 7 | command exit codes | passed |
| 8. Handoff | this record, before commit | Principal Architect review is accepted; post-merge fields stay pending | passed |

## 5. Prospective recovery boundary

- Fresh plan/checkpoint required: `true`
- Fresh operator approval required: `true`
- Consumed attempt reuse authorized: `false`
- Preserved bytes usable as read-only diagnostics: `not-authorized`. A later read of the preserved quarantine would be a separate authorization. It would not make attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` valid, and it would not authorize promotion. The next transfer still requires a fresh plan and a fresh operator checkpoint
- Dynamic CPU registration still unverified: `true`
- Graph inspection/session/seal/promotion in Track 12O: `not-applicable`

`replacementPlanDigest` stays `not-issued`. `newAcquisitionPlanCreated` stays false. `newAttemptIssued` stays false.

## 6. Changed files and deviations

| Path | Purpose | Within scope | Notes |
|---|---|---|---|
| `src/patchpilot_intelligence_evals/candidate_inventory_verification.py` | reusable order-independent verifier and contract digest | yes | synthetic trees only |
| `src/patchpilot_intelligence_evals/candidate_inventory_cli.py` | `candidate-inventory-canonicalization-validation` | yes | reads sealed records; does not call Run |
| `src/patchpilot_intelligence_evals/cli.py` | register the validator | yes | |
| `src/patchpilot_intelligence_evals/corrected_abi_execution.py` | live Track 12N executor uses the verifier | yes | seal list order unchanged |
| `src/patchpilot_intelligence_evals/restored_source_execution.py` | same inventory block in the other executor copy | yes | no attempt is resumed |
| `tests/test_candidate_inventory_verification.py` | synthetic positive and negative matrix | yes | |
| `tests/test_track12n_implementation_review.py` | historical review still records the failed gate | yes | live source assertion now requires the corrected call |
| `tests/test_workflows.py` | validator order | yes | |
| `tests/test_repository.py` | README and help coverage | yes | |
| `.github/workflows/validate.yml` | Repository Contracts step | yes | validator only |
| `README.md` | command and pending-review summary | yes | |
| `docs/architecture/candidate-inventory-canonicalization.md` | invariant and recovery boundary | yes | |
| `docs/architecture/corrected-abi-controlled-acquisition.md` | pointer from the Track 12N architecture note | yes | historical failure paragraph kept |
| `docs/operations/track12o-inventory-canonicalization.md` | operator procedure | yes | |
| `docs/execution-records/intelligence-track-12o.md` | this live record | yes | |
| `src/patchpilot_intelligence_evals/track12o_implementation_review.py` | accepted review builder and `review_digest` | yes | digest is computed |
| `src/patchpilot_intelligence_evals/track12o_review_cli.py` | `track12o-implementation-review-validation` | yes | does not call Run |
| `candidates/authorization/track12o-implementation-review.json` | sealed review | yes | digest `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6` |
| `schemas/track12o-implementation-review.schema.json` | closed review schema | yes | |
| `docs/provenance/track12o-implementation-review.md` | acceptance narrative | yes | |
| `tests/test_track12o_implementation_review.py` | review seal and frozen authority | yes | |

| Deviation | Authority impact | Decision | Approved by | Status |
|---|---|---|---|---|
| Device-node creation returned errno 1, `Operation not permitted` | none | skip that fixture with the platform reason; do not treat the skip as a pass | implementation session | recorded |
| Dangling-link classification uses one no-open stat of the target | none | no target bytes are hashed; this matches the seal's `exists` classification | implementation session | recorded |
| Track 12N test no longer requires the order-sensitive source lines | none | the sealed review still says the Track 12N acceptance did not modify the comparator; the live executor is corrected | implementation session | recorded |
| Case-collision diagnostic named only the later directory entry | none | the diagnostic is now the deterministically sorted pair; the failure code stays `case-collision` | Principal Architect review | corrected |
| Executor regression covered one acquisition module directly | none | both executors are asserted to call the shared verifier | Principal Architect review | corrected |

No sealed plan, checkpoint, review, provenance file, or consumed-attempt record was edited. No schema file was added.

## 7. Verification gate

| Gate | Exit code | Result | Count/digest/evidence |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages; `Checked 17 packages in 0.13ms` |
| Ruff format | 0 | passed | `808 files already formatted` |
| Ruff lint | 0 | passed | `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 519 source files` |
| Unrestricted pytest | 0 | passed | `1237 passed, 1 skipped in 938.90s` |
| Track 12O validators | 0 | passed | contract `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`; disposition `inventory-canonicalization-contract-corrected`; `reviewStatus` `pending-principal-architect-review` |
| Track 12N implementation-review validator | 0 | passed | review `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`; state `transfer-rejected`; attempt consumed |
| All merged validators | 0 | passed | 235 argument-free workflow commands; 0 failed; elapsed 249.62s |
| Corpus/baseline/fixture/comparison/calibration | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases, status `pass`; baseline `productionReady` false; calibration `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, 8 fixtures, `not-approved`, `productionReady` false |
| Workflow/dependency policy | 0 | passed | 3 workflows, 5 pinned actions, ruleset `not-applied`; 19 packages, denied 0 |
| Docs/relative links | 0 | passed | `test_relative_links_resolve` after this record |
| Prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean after this record |
| Git status and untracked inventory | 0 | passed | section 6; sealed Track 12N files absent |

The single pytest skip is `test_device_node_is_rejected_when_the_platform_allows_it`: device node creation is unsupported on this platform, errno 1, `Operation not permitted`.

## 8. Scope and mutation proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Payload transfer | 0 | no download and no body transfer in this Session | passed |
| Consumed Track 12N attempt modified | false | attempt id unchanged; `candidates/local-records` is not in the diff | passed |
| Historical files/root mutated | false | plan, checkpoint, review, provenance, and Track 12N execution record are not in the diff | passed |
| New external root created | false | tests use pytest `tmp_path` only | passed |
| Real graph/library/session/Run | false | verifier contains no graph, session, or Run call | passed |
| Seal or promotion issued | false | no seal or promotion call was added | passed |
| Operator approval issued | false | `operatorApproval` stays `not-issued` | passed |
| Dependency/lockfile changed | false | `pyproject.toml` and `uv.lock` are not in the diff | passed |

## 9. Independent verification and review

- Independent verifier and independence: the implementation-session review was separate and read-only. The review-session verifier is a fresh agent that did not own the implementation or this acceptance update. Its result is in section 12.
- Principal Architect review: `accepted`
- Final disposition: `inventory-canonicalization-contract-corrected`
- Canonical review digest: `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`
- Operational authority: unchanged and withheld
- Post-merge fields: `pending`
- Implementation-session fingerprint, recorded before the review corrections. It is not the review-session tree:
  - `git status --short --branch` SHA-256 `43d4513c99c8d3293d6077fd53d737414de6c8d077d4d37d282fcb94f2a72cb8`, 800 bytes
  - `git diff HEAD` SHA-256 `9c901ee4b1046ea43d48b488e976203b59e9c37dd52273a12d2f257e0f1d38e7`, 39,992 bytes
  - untracked content inventory SHA-256 `e0ebe0363ffe2c59b0f12753ef570ca174825c5583b8460172dc897f567527e9`, 5 files
- Findings from that implementation review: enumeration order does not decide membership; duplicates are rejected before comparison maps and sets; unsafe objects are rejected before payload reads; sealed Track 12N identities are outside the diff; inventory failure returns before graph inspection, seal, and promotion.
- Residuals closed by this review: the case-collision diagnostic is the deterministically sorted pair, and both executors have an explicit shared-verifier assertion. Dangling-link labeling still stats the target without hashing it.
- Bounded corrections applied in this review: deterministic case-collision diagnostics, and an explicit regression that both executors call the shared verifier.
- Final independent verification: section 12, verdict `PASS`. The verifier did not edit files.

## 10. Final authority state

```text
inventoryCanonicalizationDisposition: inventory-canonicalization-contract-corrected
track12nAttemptConsumed: true
track12nHistoricalInventoryGate: failed
newAcquisitionPlanCreated: false
newAttemptIssued: false
operatorApproval: not-issued
payloadTransferAuthorized: false
acquisitionAuthorized: false
providerBindingDynamicallyVerified: false
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

This disposition is the accepted inventory-canonicalization correction. It does not reuse the consumed attempt or authorize acquisition. Operational authority stays unchanged and withheld.

## 11. Proposed commit and post-merge

- Proposed successful outcome commit: `fix(evals): canonicalize candidate inventory verification`
- Principal Architect review: `accepted`
- Required protected checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review.
- PR, merge SHA, merged checks, and main synchronization: `pending`

No commit, push, pull request, merge, release, or deployment was performed.

## 12. Review-session verification

Principal Architect review is `accepted`. The final disposition is `inventory-canonicalization-contract-corrected`. The canonical review digest is `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`. Operational authority is unchanged and withheld. Post-merge fields are `pending`.

The command results below are the review-session observations. Section 7 remains the earlier implementation-session gate. The single pytest skip is `test_device_node_is_rejected_when_the_platform_allows_it`: errno 1, `Operation not permitted`. That skip is not a pass.

| Gate | Exit code | Result | Count/digest/evidence |
|---|---|---|---|
| `uv sync --frozen` | 0 | passed | 17 packages; `Checked 17 packages in 0.13ms` |
| Ruff format | 0 | passed | `812 files already formatted` |
| Ruff lint | 0 | passed | `All checks passed!` |
| Strict mypy | 0 | passed | `Success: no issues found in 522 source files` |
| Unrestricted pytest | 0 | passed | `1241 passed, 1 skipped in 954.57s` |
| `candidate-inventory-canonicalization-validation` | 0 | passed | contract `dfeeadd3731afd99363b4407213d24064057cbde150b037756e178800f07504f`; disposition `inventory-canonicalization-contract-corrected`; contract `reviewStatus` `pending-principal-architect-review` |
| `track12o-implementation-review-validation` | 0 | passed | review `dac02afeba7635bae91d55e5e0aae9cabe15a194322485b0e6118cf1950167e6`; verdict `INVENTORY CANONICALIZATION CONTRACT CORRECTED`; `deviceNodeStatus` `skipped` |
| `track12n-implementation-review-validation` | 0 | passed | review `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`; state `transfer-rejected`; attempt consumed; inventory gate `failed` |
| All merged validators | 0 | passed | 238 argument-free workflow commands, invoked through `main`; 0 failed; elapsed 270.60s |
| Corpus and baseline | 0 | passed | corpus `49fe79544a26de429afe865fbd2666828bf26a6da30efe6d87f3b0fdfbd0989c`, 24 cases, status `pass`; baseline `productionReady` false |
| Fixture, comparison, and calibration | 0 | passed | calibration `8a7006de7b45e13be629bf29259e27ec52bcecb5c8b3126dc7ebbe5856c9467f`, 8 fixtures, `not-approved`, `productionReady` false; comparison validation status `ok` |
| Workflow-policy validation | 0 | passed | 3 workflows, 5 pinned actions, ruleset `not-applied` |
| Dependency-architecture-policy validation | 0 | passed | 19 packages, denied 0 |
| Documentation and relative links | 0 | passed | `test_relative_links_resolve` inside the pytest run, repeated after this table |
| Prohibited-artifact scan | 0 | passed | `find` printed no `tokenizer.json`, `.onnx`, `.onnx_data`, or `onnxruntime-linux-x64-*.tgz` |
| `git diff --check` | 0 | passed | clean after the verifier note below |

Independent verifier: a fresh agent that did not own the implementation or this review update. It did not edit files. The tree it checked had `git status --short --branch` SHA-256 `28962ae2331662c7468b7727219dce8cb4b4c1469ee4c1ca7175f4402d2a1d29` at both the start and the end of its check. Verdict `PASS`. This note was added after that check. `test_relative_links_resolve` and `git diff --check` were run again after this note.
