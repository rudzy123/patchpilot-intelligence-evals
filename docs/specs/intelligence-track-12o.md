# Intelligence Track 12O: Candidate Inventory Canonicalization Correction

> **Authority:** This committed Session specification governs only Track 12O in `patchpilot-intelligence-evals`. Repository security rules and sealed historical records prevail. Any conflict or scope expansion requires a stop and Principal Architect review. This is not an acquisition approval.

## 1. Identity and mission

- **Repository:** `patchpilot-intelligence-evals` only. Do not inspect or modify sibling repositories.
- **Branch:** `fix/intelligence-track-12o-inventory-canonicalization`
- **Authority commit:** `docs(spec): define Intelligence Track 12O`
- **Proposed outcome commit:** `fix(evals): canonicalize candidate inventory verification` (only if accepted).
- **Baseline:** Track 12N merged and closed as `candidate-acquisition-failed`, failure `inventory-mismatch`; its single-use attempt is consumed. The runtime archive, library, dependency closure and all eight candidate file sizes and hashes matched, but inventory verification failed because sorted observed paths were compared with unsorted plan paths. Graph inspection, dynamic provider registration, session creation, seals and promotion did not occur.

**Mission:** Correct the reusable candidate-inventory verifier so filesystem enumeration order cannot cause false rejection, while preserving exact path-set closure, file safety, byte identity, deterministic evidence and fail-closed behavior. Define the prerequisites for a new authorized acquisition/verification attempt. No actual acquisition or model operation occurs in this Session.

## 2. Governing evidence and identities

Before editing, read `AGENTS.md` at all applicable levels, repository governance/security rules, current acquisition modules and tests, and Tracks 12L–12N specifications, execution records, implementation reviews and schemas. Validate the merged Track 12N review using the repository's actual validator.

- Track 12N review digest: `92d553cd71875ed3ebe408822c631e3e42ac80ab0f9f82a345a8c5bd9ce31b35`.
- Track 12N plan digest: `bc018bce723e58adf1f417c2dc61e241717e6ac10c5b732a734dbb9386e0e0f1`.
- Track 12N checkpoint digest: `082f721cd2b9a147f6fcd25a6fef3a6b29b2d4968b53a4a478d560fd5932be39`.
- Consumed Track 12N attempt: `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942`.
- Track 12M CPU ABI digest: `28109a7b6e0df9f6b7184b7fce05d75391164331a89586d517fb2015bd1ccf66`.
- Runtime source authority digest: `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`.
- Candidate inventory digest: `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`.
- Rendering protocol digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`.

Verify clean synchronized `main` before branching. After committing this specification and the pending execution record, require `HEAD^ == origin/main` and a clean working tree. Stop on identity or ancestry mismatch.

## 3. Required architectural invariant

**Inventory equality is equality of exact normalized relative-path identities and their bound file attributes, not equality of enumeration sequences.**

For expected entries E and observed entries O:

1. Validate every relative path before comparison: no absolute paths, `..`, empty segments, platform separator ambiguity, NUL, duplicate separators or traversal; use the repository's existing path contract rather than inventing a second incompatible normalization rule.
2. Reject duplicate expected or observed normalized paths **before** constructing maps or sets. No last-write-wins behavior.
3. Require `keys(E) == keys(O)` and exactly eight required candidate files for the pinned SmolLM3 plan. Report missing and unexpected paths separately, deterministically.
4. Require each observed object to be a regular file under the authorized root; reject symlinks (including path-chain escapes), directories, FIFOs, sockets, devices, hardlink escapes and unsafe path resolution. Use descriptor-relative/no-follow techniques where established by repository policy; do not replace safe inspection with a race-prone path check.
5. Compare exact byte size and streaming SHA-256 against the authoritative per-file expectations. For files without an upstream digest, preserve the existing local-digest evidence rule; do not invent an expected upstream hash.
6. Do not conflate transport order, directory-walk order, plan-list order, and canonical evidence order. Canonical serialization may sort entries by exact normalized relative path, with fixed encoding and separators, **only where the existing digest contract authorizes that representation**.
7. Preserve historical plan, inventory, checkpoint and review digests. Do not retroactively recompute or reserialize sealed Track 12N records. If a prospective canonical representation would change an existing sealed digest, stop and define a versioned successor contract for a later Session rather than silently migrating history.
8. Distinguish `inventory-membership-passed` from `complete-inventory-verification-passed`: membership alone is insufficient without type, size and digest checks.

The correction must remain candidate-neutral in reusable code; the eight-file SmolLM3 fixture is a test case, not a new hard-coded executor assumption.

## 4. Implementation scope

Cursor owns repository inspection and implementation details within these boundaries:

- Correct the existing reusable inventory comparator and its error classification, not the sealed acquisition-plan content.
- Reuse existing schema, canonical-digest, path-safety and streaming-hash facilities.
- Keep an explicit duplicate-detection phase before key-set comparison.
- Make missing/unexpected path reports stable and actionable; preserve existing failure taxonomy unless a versioned extension is required.
- Preserve transactional verification: no seal, promotion or downstream graph/load step when any inventory gate fails.
- Update only the relevant acquisition validator, tests and concise architecture/operations documentation. Avoid new per-narrative schemas, broad refactors or repeated frozen-field boilerplate.
- Use **synthetic, temporary test fixtures only**. Do not read, hash, open, repair, reclassify or execute the preserved Track 12N external payloads during this Session; rely on sealed historical evidence for that attempt.

### Required regression matrix

At minimum test:

- all eight correct files in original, reverse, randomized and filesystem-walk orders produce the same verification outcome;
- canonical evidence is byte-identical across permutations where the current versioned contract permits canonical sorting;
- duplicate expected path and duplicate observed path rejected;
- missing file, extra file and same-count substitution rejected;
- same path with wrong size or wrong SHA-256 rejected;
- symlink, directory, FIFO, device and unsafe hardlink/path escape rejected using safe synthetic fixtures (skip unsupported fixture creation with an explicit platform reason, not a false pass);
- path normalization collision and traversal rejected;
- failure is reported before graph inspection, session creation, seal or promotion;
- consumed Track 12N attempt and historical digests remain unchanged;
- no `Run` or provider broadening introduced.

## 5. Authority boundaries and stop conditions

**Permitted:** static code/schema inspection; bounded verifier correction; synthetic fixtures; focused tests; validators; execution-record and documentation updates; independent review.

**Prohibited:** runtime or candidate payload transfer; using the consumed Track 12N attempt as an input to the corrected verifier; external-root creation, cleanup, chmod, move or mutation; actual graph inspection; ONNX Runtime library/session loading; `Run`; tokenization; empirical screening; verification seal; promotion; operator approval; commit/push/PR/merge by Cursor.

Stop if a safe comparison cannot be implemented without changing sealed historical identities, if expected per-file hash authority is ambiguous, if safe file-type inspection requires an unapproved dependency, if historical roots would be touched, or if the work exceeds one bounded PR.

## 6. Ordered tasks

1. **Baseline:** establish authority ancestry, Track 12N failure seal and consumed attempt, current comparator and canonical-digest contracts.
2. **Invariant proof:** document expected/observed identity semantics, duplicate handling, file-type and path safety, digest/size validation and canonical serialization boundaries.
3. **Bounded correction:** update reusable comparator and deterministic failure reporting, preserving sealed records and acquisition authority.
4. **Synthetic regression:** implement the full positive/negative matrix, including shuffled order and fail-closed downstream guards.
5. **Prospective recovery contract:** define what a **fresh** later Session must revalidate, and whether a new acquisition or separately authorized read-only verification is needed. Do not authorize reuse of consumed attempts or promotion of preserved bytes.
6. **Durable evidence:** update concise architecture/provenance as needed and the live execution record; compute a versioned correction digest if repository conventions require one.
7. **Verification:** frozen sync, Ruff, strict mypy, complete pytest, Track 12O validators, Track 12N review validation, all merged validators, workflow/dependency policies, corpus/baseline/fixture/comparison/calibration checks, docs/links, prohibited-artifact scan, `git diff --check`, scoped Git inventory, and fresh independent verifier.
8. **Handoff:** report corrected invariant, changed paths, tests, deviations, exact verification and frozen authority. Stop before implementation commit.

## 7. Acceptance and disposition

A successful Session requires all regression tests and merged validators to pass, unchanged `pyproject.toml`/`uv.lock`, unchanged historical Track 12N records and external evidence, no real payload operation, and independent verification after final review corrections.

Final disposition exactly one:

- `inventory-canonicalization-contract-corrected`
- `inventory-contract-correction-withheld`
- `blocked-by-unresolved-authority`

Even success means **static/synthetic verifier correction only**. It does not make the consumed Track 12N attempt valid or authorize acquisition, graph inspection, dynamic CPU registration, sealing or promotion.

Frozen state:

```text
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

## 8. Handoff and independent review

Return: baseline and ancestry, exact defect and correction, duplicate/path/type/size/hash semantics, canonical serialization policy, full synthetic regression results, files changed, historical preservation proof, verification, independent findings, residual risks and next Session recommendation.

End exactly one:

`INTELLIGENCE TRACK 12O READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

`INTELLIGENCE TRACK 12O BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`

Copilot performs the Principal Architect implementation review. A **fresh, separate Cursor Agent chat** applies only authorized bounded review corrections and runs final independent verification. Rudolf authorizes outcome commit and protected PR.
