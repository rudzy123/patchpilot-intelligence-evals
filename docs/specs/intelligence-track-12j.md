Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing, provenance, and committed repository state. If those disagree, stop and report the conflict. This file is not an ADR.

# Intelligence Track 12J: Restored ONNX Runtime v1.31.1 Source Authority Confirmation

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12J
- **Mission:** Revalidate the restored official ONNX Runtime v1.31.1 release and Linux x64 CPU asset, prove exact identity continuity with the sealed runtime contract, and seal prospective runtime-source authority without accepting payload bytes or authorizing acquisition.
- **Base commit:** Parent of the authority commit adding this specification and execution record. Before implementation, require `git rev-parse HEAD^` to equal `git rev-parse origin/main`.
- **Expected state:** Track 12I merged; decision token `wait-for-exact-runtime-restoration`; `restorationObserved: true`; `furtherWaitingRequired: false`; exact v1.31.1 runtime preserved; runtime qualification and acquisition unauthorized; Track 12H remains valid historical evidence.
- **Branch:** `docs/intelligence-track-12j-runtime-source-confirmation`
- **Change type:** Review-only, metadata-only source-authority confirmation, sealed authority records, focused tests, documentation, and Repository Contracts integration.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12J`
- **Recommended outcome commit:** `docs(evals): confirm ONNX Runtime v1.31.1 source authority`

## Architectural Outcome

Track 12J must answer:

> Does the currently restored official release metadata bind the exact ONNX Runtime v1.31.1 Linux x64 CPU archive strongly enough to seal prospective source authority for a later corrected acquisition-plan update?

Track 12J must:

1. Recompute and preserve all Track 12H and Track 12I authority.
2. Requery the official release-by-tag endpoint for `v1.31.1`.
3. Requery exact asset metadata by asset ID `679207935`.
4. Confirm release ID, tag, target commit, state, timestamps, draft/prerelease status, and exact asset uniqueness.
5. Confirm asset name, architecture, size, state, content type, URLs, and official digest.
6. Confirm the official digest equals the previously sealed archive SHA-256.
7. Record that the release is not immutable and define future revalidation requirements.
8. Seal release metadata, asset metadata, route policy, and runtime-source authority digests.
9. Preserve Track 12H as historically correct and Track 12G checkpoint as non-approvable.
10. Authorize only a later corrected acquisition-plan source-binding update.

Final disposition must be exactly one:

- `runtime-source-authority-confirmed`;
- `runtime-source-identity-diverged`;
- `runtime-asset-missing-or-duplicate`;
- `runtime-release-state-ineligible`;
- `blocked-by-unresolved-authority`.

No disposition authorizes payload transfer.

## Governing Authority

Before editing, reread all repository governance and security files; protected workflows; Repository Contracts; Track 8A; Tracks 12D through 12I specifications, execution records, authorization records, and implementation reviews; current route policy, runtime landscape, path decision, schemas, validators, CLI commands, and tests.

Use only official GitHub release-by-tag metadata, exact official release-asset metadata, and official GitHub REST API documentation. Do not use mirrors, package indexes, cached URLs, or community reports.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Runtime Identity

- Repository: `microsoft/onnxruntime`
- Tag: `v1.31.1`
- Expected release ID: `424667771`
- Expected tag commit: `6af1a932e2286d5c58166085d24c68783033edee`
- Asset: `onnxruntime-linux-x64-1.31.1.tgz`
- Expected asset ID: `679207935`
- Expected size: `11,413,655` bytes
- Expected official digest: `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Library: `libonnxruntime.so.1.31.1`
- Library SHA-256: `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Provider: `CPUExecutionProvider`

No newer version, different architecture, alternate package source, repackaged archive, or historical runtime may substitute.

## Historical Baseline

Preserve without modification:

- Track 12H verdict `RUNTIME ASSET OFFICIALLY UNAVAILABLE` on 2026-12-05;
- Track 12H review digest `eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd`;
- Track 12I decision `wait-for-exact-runtime-restoration`;
- Track 12I landscape digest `41275af2e2cb334ede33371841f63385ebb4dd8ecde04c62d652b2d7eb9700b1`;
- Track 12I comparison digest `dbba30fd7ab81d8651cbfb9f4f364677f90be9d25b92f23718b209dcb758a01e`;
- Track 12I decision digest `82e6997a287ff181c39fe08bc2dfbadc5f4c01b7d4b8065c823cb94af9e75090`;
- Track 12I review digest from the merged record;
- Track 12G checkpoint remains non-approvable and non-reusable;
- no payload, root, attempt, graph, session, or `Run` exists.

The 2026-12-08 restoration observation is prospective evidence and does not rewrite Track 12H.

## Invariants

### Metadata-only and zero-payload

Track 12J must not:

- request or save the runtime binary body;
- perform a bounded-range request;
- download candidate files;
- create an acquisition plan, attempt ID, approval, or external root;
- reuse the historical runtime;
- load a graph, create a session, or call `Run`;
- change dependencies;
- modify historical records.

### Official metadata endpoints

Use:

1. `GET /repos/microsoft/onnxruntime/releases/tags/v1.31.1` with JSON accept.
2. `GET /repos/microsoft/onnxruntime/releases/assets/679207935` with JSON accept.
3. Official GitHub API documentation as behavioral authority.

No binary accept header is permitted in Track 12J.

### Release confirmation

Require:

- HTTP `200`;
- release ID `424667771`;
- tag `v1.31.1`;
- target commit `6af1a932e2286d5c58166085d24c68783033edee` or exact equivalent immutable target evidence;
- draft `false`;
- prerelease `false`;
- release identity internally consistent;
- exact selected CPU asset appears once in the release asset list.

Any missing, duplicate, or diverging identity fails closed.

### Asset confirmation

Require:

- asset ID `679207935`;
- exact name `onnxruntime-linux-x64-1.31.1.tgz`;
- state `uploaded`;
- size `11,413,655`;
- architecture `linux-x64` from the exact asset name and release context;
- official digest equal to `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`;
- API asset URL and browser download URL consistent with repository/tag/name;
- no conflicting duplicate asset.

If the official digest is absent or different, source authority is not confirmed.

### Non-immutable release handling

Because the release is not marked immutable, sealed authority must require a future acquisition preflight to revalidate immediately before approval:

- release ID;
- tag target;
- asset ID;
- asset name;
- state;
- size;
- official digest;
- uniqueness;
- draft/prerelease status.

Any drift invalidates future transfer authority before body acceptance.

### Route policy

Seal separate metadata routes:

- release-by-tag metadata to `api.github.com`, terminal JSON `200`;
- exact asset metadata to `api.github.com`, terminal JSON `200`.

Record browser download URL as future binary identity only. Do not observe signed delivery routes. No suffix-wide trust. No credentials. No signed query persistence.

### Source-authority seal

If all identities match, seal:

- authority version;
- release metadata digest;
- asset metadata digest;
- selected-asset-list digest;
- metadata-route-policy digest;
- runtime-source-authority digest;
- future preflight requirements;
- Track 12G checkpoint disposition;
- frozen authority fields.

The source-authority digest must exclude retrieval timestamps, transient headers, rate-limit fields, host identity, local paths, and operator identity.

### Track 12G checkpoint

Preserve checkpoint `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433` as:

- non-approvable;
- non-reusable;
- attempt not issued;
- historical record unchanged.

Restored source authority cannot resurrect that checkpoint.

### Next authority boundary

A successful Track 12J result authorizes only a later Session to prospectively bind the confirmed runtime source into a corrected acquisition plan and create a fresh machine checkpoint. It does not authorize transfer directly.

### Frozen authority

```text
runtimeQualificationAuthorized: false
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

## Assumed Repository State

Before editing, prove synchronized main, clean authority ancestry, Track 12I merged, Track 12I review valid, Track 12H unchanged, failed checkpoints non-reusable, no active attempt/root/payload, dependencies unchanged, and production authority frozen. Stop on mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- official release and asset metadata evidence;
- confirmed runtime-source authority and route policy;
- future revalidation contract;
- Track 12G checkpoint disposition reference;
- consolidated schemas, validators, focused tests, documentation, and Repository Contracts integration.

Not permitted:

- binary or candidate payload transfer;
- acquisition-plan implementation;
- runtime qualification;
- graph/session execution;
- prompt, adapter, scorer, corpus, or calibration changes;
- broad refactoring;
- historical mutation;
- selection, integration, release, or deployment.

## Required Repository Additions

Prefer consolidation and reuse generic sealed-record infrastructure:

```text
docs/
├── architecture/
│   └── restored-runtime-source-authority.md
├── provenance/
│   └── track12j-runtime-source-confirmation.md
├── specs/
│   └── intelligence-track-12j.md
└── execution-records/
    └── intelligence-track-12j.md

schemas/
├── restored-runtime-metadata.schema.json
└── restored-runtime-source-authority.schema.json

candidates/authorization/
├── onnxruntime-v1311-restored-metadata.json
└── onnxruntime-v1311-source-authority.json

src/patchpilot_intelligence_evals/
└── restored_runtime_source_authority.py

tests/
└── test_restored_runtime_source_authority.py
```

Do not create empty placeholders or one module per narrative record.

## Ordered Execution Plan

### Task 1: Verify merged Track 12I baseline

Recompute all governing digests, confirm Track 12H unchanged, and prove zero operational side effects.

### Task 2: Retrieve official release metadata

Query the exact release-by-tag JSON endpoint. Record complete release identity and asset-list digest.

### Task 3: Retrieve exact asset metadata

Query asset ID `679207935` using JSON accept. Record exact asset identity and official digest.

### Task 4: Validate continuity and uniqueness

Compare all release and asset fields with sealed expectations. Fail on drift, missing digest, duplicate asset, draft, or prerelease.

### Task 5: Seal prospective source authority

Generate canonical metadata, route-policy, source-authority, and future-revalidation digests. Preserve frozen authority.

### Task 6: Focused implementation and tests

Implement consolidated validators and tests for exact identity, uniqueness, digest conflicts, non-immutable revalidation, and historical stability.

### Task 7: Verification and independent review

Run frozen sync, Ruff, mypy, complete pytest, Track 12J validators, all merged validators, policy/docs/artifact/Git checks, and a fresh independent verifier.

### Task 8: Principal Architect handoff

Complete execution record and return evidence. Stop before outcome commit.

## Stop Conditions

Stop on authority mismatch, release/asset `404`, identity drift, duplicate or missing CPU asset, draft/prerelease state, missing or conflicting official digest, authentication requirement, binary-body acceptance, signed URL persistence, dependency change, historical mutation, or work exceeding one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12I review validation; all Track 12J validators; release/asset metadata fixture tests; exact uniqueness tests; digest match/conflict tests; non-immutable revalidation tests; historical-stability tests; frozen-authority tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Confirm zero runtime/candidate payload, range request, attempt, root, graph, session, `Run`, approval, acquisition, selection, or production authority.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/ancestry
3. Track 12I baseline
4. Track 12H historical stability
5. Official release identity
6. Exact asset identity and uniqueness
7. Official digest continuity
8. Non-immutable revalidation contract
9. Metadata route policy
10. Source-authority and metadata digests
11. Track 12G checkpoint status
12. Files changed/deviations
13. Verification/independent review
14. Frozen authority
15. Proposed commit/PR
16. Exact next recommendation

Final verdict must be exactly one:

- `RUNTIME SOURCE AUTHORITY CONFIRMED`
- `RUNTIME SOURCE IDENTITY DIVERGED`
- `RUNTIME ASSET MISSING OR DUPLICATE`
- `RUNTIME RELEASE STATE INELIGIBLE`
- `BLOCKED BY UNRESOLVED AUTHORITY`

End exactly one:

`INTELLIGENCE TRACK 12J READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12J BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
