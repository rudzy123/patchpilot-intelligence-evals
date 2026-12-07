Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing, provenance, and committed repository state. If those disagree, stop and report the conflict. This file is not an ADR.

# Intelligence Track 12H: ONNX Runtime Source Authority Resolution

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12H
- **Mission:** Establish prospective official-source authority for the exact ONNX Runtime v1.31.1 archive required by SmolLM3 acquisition, using official GitHub release metadata and zero-payload or strictly bounded metadata methods; seal one runtime-source identity and route policy, or fail closed.
- **Base commit:** Parent of the authority commit adding this specification and execution record. Require `HEAD^ == origin/main` before implementation.
- **Expected state:** Track 12G merged with `PREFLIGHT FAILED BEFORE APPROVAL`; candidate routes proven; runtime archive source unresolved; no approval, attempt, root, payload, graph load, session, or `Run`.
- **Branch:** `docs/intelligence-track-12h-runtime-source-authority`
- **Change type:** Review-only, zero-payload source-authority resolution, schema/record validation, focused tests, documentation, and Repository Contracts integration.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12H`
- **Recommended outcome commit:** `docs(evals): resolve ONNX Runtime source authority`

## Architectural Outcome

Track 12H must answer:

> What exact official release, asset, metadata endpoint, delivery method, expected size, and cryptographic identity prospectively authorize later acquisition of the required ONNX Runtime v1.31.1 archive?

Track 12H must determine:

1. Exact official repository and release identity for tag `v1.31.1`.
2. Release ID, immutable tag/target identity, publication state, and timestamps.
3. Exact Linux x64 archive asset name and asset ID.
4. Exact asset size, content type, state, browser download URL, API asset URL, and official digest if published.
5. Whether the previously sealed archive SHA-256 remains consistent with official metadata.
6. Whether `HEAD` is unsupported or inappropriate on the browser URL.
7. Whether official release metadata alone is sufficient to bind the asset before transfer.
8. Whether the asset API with `Accept: application/octet-stream` may return `200` or `302` and how later transfer must handle either result.
9. Whether a zero-body or one-byte bounded-range preflight can be authorized prospectively without masquerading as a full download.
10. Exact route classes and redaction rules for metadata and future binary delivery.
11. Whether Track 12G checkpoint `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433` remains non-approvable.
12. Whether a replacement corrected acquisition plan is required before another attempt.

Final disposition must be exactly one:

- `runtime-source-authority-resolved`;
- `runtime-asset-officially-unavailable`;
- `bounded-range-method-required`;
- `fresh-runtime-identity-conflict`;
- `blocked-by-unresolved-authority`.

No disposition authorizes payload transfer.

## Governing Authority

Before editing, reread all repository governance and security files; protected workflows; Track 8A; Tracks 12D through 12G specifications, execution records, authorization records, and implementation reviews; corrected route-policy authority; runtime-durability decision; current schemas, validators, CLI commands, and tests.

Also use only official GitHub documentation and official GitHub API/release metadata for external claims. GitHub documents that release-asset API downloads may return either `200` or `302`, and public assets may be accessed without authentication. The later implementation must handle both outcomes prospectively rather than assuming browser-URL `HEAD` behavior.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Runtime Identity

- Version/tag: `v1.31.1`
- Archive SHA-256: `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Expected prior archive size: `11,413,655` bytes
- Library: `libonnxruntime.so.1.31.1`
- Library SHA-256: `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Provider: `CPUExecutionProvider`

Track 12H must not substitute a newer version, architecture, build, archive, package source, or community mirror.

## Historical Baseline

Preserve:

- Track 12F corrected plan and route evidence unchanged;
- Track 12G verdict `PREFLIGHT FAILED BEFORE APPROVAL`;
- Track 12G local checkpoint non-approvable;
- candidate routes passed;
- runtime browser-route `HEAD` returned `404` and accepted zero body bytes;
- no attempt/root/payload/graph/session/Run occurred;
- operator approval remains `not-issued`.

Do not reinterpret or rerun Track 12G.

## Invariants

### Review-only and zero-payload

Track 12H must not:

- download or save the runtime archive;
- accept more than the explicitly authorized bounded metadata/range bytes, and default to zero bytes;
- download candidate files;
- create an attempt, staging, quarantine, verified, cache, or result root;
- issue operator approval;
- reuse the historical runtime;
- load a graph, create a session, or call `Run`;
- change dependencies;
- alter historical records or artifacts.

### Official-source precedence

Use, in order:

1. Official GitHub repository release-by-tag API metadata.
2. Official release asset metadata by asset ID.
3. Official GitHub REST API documentation for asset behavior.
4. Official release HTML as corroboration only.
5. Browser download URL only as identity metadata, not as the sole preflight mechanism.

No blog, mirror, package index, community archive, or cached signed URL may establish authority.

### API version and headers

Bind a specific supported GitHub REST API version already compatible with repository policy. Metadata requests must use `Accept: application/vnd.github+json`. Binary asset behavior must use `Accept: application/octet-stream` only in synthetic tests or a prospectively authorized bounded probe. No authentication is permitted unless the public endpoint unexpectedly requires it, in which case stop.

### Release identity

Record and validate:

- owner/repository;
- tag name;
- release ID and node ID;
- target commitish or immutable target evidence;
- draft/prerelease state;
- created, published, and updated times;
- official HTML/API URLs;
- full asset list digest;
- exact selected asset uniqueness.

Multiple assets with the same selected name or conflicting release metadata block authority.

### Asset identity

For the exact selected archive, record:

- asset ID and node ID;
- exact name;
- state `uploaded`;
- content type;
- exact size;
- API asset URL;
- browser download URL;
- creation/update timestamps;
- uploader identity as provenance only;
- official `digest` field, if present;
- whether official digest equals the sealed SHA-256.

If official metadata omits a digest, retain the sealed expected SHA-256 as preexisting authority and require local streaming SHA-256 after future transfer. Absence of an official digest is not itself a conflict.

### Method classification

Classify each method separately:

- release metadata `GET`: metadata-only and permitted;
- asset metadata `GET` with JSON accept: metadata-only and permitted;
- browser URL `HEAD`: observational only; failure does not prove asset absence;
- asset API octet-stream request: future transfer method; API may return `200` or `302`;
- `Range: bytes=0-0`: bounded probe only if GitHub semantics, body cap, redirect handling, and cleanup are sealed prospectively.

Do not represent `HEAD` support as required if official API metadata closes the source identity.

### Bounded-range policy

Track 12H may design and test a bounded-range policy synthetically. A live one-byte request is permitted only if all of these are committed before execution within this Session:

- exact endpoint and asset ID;
- `Range: bytes=0-0`;
- maximum accepted body bytes `1`;
- immediate connection abort on larger body or ignored range;
- no file persistence;
- SHA-256 over the one byte used only as transport evidence, never archive identity;
- every redirect validated before body acceptance;
- signed query redaction;
- observed status limited to explicitly approved `206`, `302`, or documented `200` behavior;
- no automatic retry.

If the specification cannot be met with current implementation authority, choose `bounded-range-method-required` and perform no live probe.

### Route authority

The future runtime route policy must distinguish:

- `github-release-metadata` route to `api.github.com` with terminal JSON `200`;
- `github-release-asset-api` route keyed by exact asset ID;
- `github-release-binary` route that may return direct `200` or one `302` to an exact observed GitHub-controlled delivery host class.

No suffix-wide trust. Temporary signed query values are never persisted. A later transfer revalidates every hop before accepting body byte one.

### Digest conflict

Use `fresh-runtime-identity-conflict` if any official digest is present and differs from the sealed archive SHA-256, or if exact asset name/size/version/architecture conflicts with sealed authority.

Do not overwrite the historical digest to make metadata fit.

### Track 12G disposition

Create a new disposition record marking the failed Track 12G checkpoint:

- non-approvable;
- non-reusable;
- no attempt issued;
- historical record unchanged.

### Replacement authority

If source authority is resolved, seal:

- runtime-source authority version;
- release/asset metadata digest;
- exact source method;
- asset API and browser URL identities;
- route-class policy;
- expected size and digest rules;
- future zero-body or bounded-range preflight method;
- Track 12G checkpoint disposition;
- frozen authority fields.

This authorizes only a later replacement acquisition plan or bounded update. It does not authorize transfer directly.

### Frozen authority

```text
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

Before editing, prove synchronized main, clean ancestry, Track 12G merged, Track 12G review valid, failed checkpoint unchanged, no active attempt/root/payload, dependencies unchanged, and production authority frozen. Stop on mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- official GitHub release/asset metadata evidence;
- runtime-source authority and route policy;
- bounded-range decision or policy;
- Track 12G checkpoint disposition;
- consolidated schemas, validators, focused tests, docs, and Repository Contracts integration.

Not permitted:

- candidate routing or historical-integrity redesign;
- payload transfer;
- acquisition-plan execution;
- prompt, adapter, scorer, corpus, or calibration changes;
- broad schema/validator refactoring;
- historical mutation;
- selection, integration, release, or deployment.

## Required Repository Additions

Prefer consolidation and reuse generic sealed-record infrastructure:

```text
docs/
├── architecture/
│   └── github-release-asset-authority.md
├── operations/
│   └── onnxruntime-source-preflight.md
├── provenance/
│   └── track12h-runtime-source-authority.md
├── specs/
│   └── intelligence-track-12h.md
└── execution-records/
    └── intelligence-track-12h.md

schemas/
├── runtime-release-metadata.schema.json
├── runtime-source-authority.schema.json
└── runtime-checkpoint-disposition.schema.json

candidates/authorization/
├── onnxruntime-release-metadata.json
├── onnxruntime-source-authority.json
└── track12g-checkpoint-disposition.json

src/patchpilot_intelligence_evals/
└── runtime_source_authority.py

tests/
└── test_runtime_source_authority.py
```

Do not create empty placeholders or one module per narrative record.

## Ordered Execution Plan

### Task 1: Verify merged Track 12G baseline

Recompute all governing digests, confirm failed checkpoint non-approvable, and prove zero operational side effects.

### Task 2: Retrieve official release metadata

Query the official GitHub release-by-tag API and exact asset metadata endpoints. Accept metadata JSON only. Record complete release and asset identity.

### Task 3: Resolve official asset identity

Match exact tag, selected asset name, architecture, size, state, URLs, and digest. Classify conflicts fail closed.

### Task 4: Decide source and preflight methods

Determine whether metadata closes identity, whether browser `HEAD` is irrelevant, and whether future API octet-stream transfer requires a bounded-range preflight policy.

### Task 5: Seal runtime-source authority

Generate canonical metadata, source-authority, route-policy, and Track 12G checkpoint-disposition digests. Preserve frozen authority.

### Task 6: Focused implementation and tests

Implement consolidated validators and synthetic tests for metadata uniqueness, digest conflicts, 200/302 behavior, route validation, redaction, and one-byte cap behavior.

### Task 7: Verification and independent review

Run frozen sync, Ruff, mypy, complete pytest, Track 12H validators, all merged validators, policy/docs/artifact/Git checks, and a fresh independent verifier.

### Task 8: Principal Architect handoff

Complete execution record and return implementation evidence. Stop before outcome commit.

## Stop Conditions

Stop on authority mismatch, unavailable official release metadata, duplicate/conflicting asset identity, official digest conflict, authentication requirement, unbounded body behavior, signed URL persistence, route ambiguity, payload acceptance above the authorized cap, dependency change, historical mutation, or work exceeding one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12G review validation; all Track 12H validators; release/asset metadata fixture tests; exact-asset uniqueness tests; digest present/absent/conflict tests; API 200/302 tests; browser-HEAD non-authority tests; bounded-range cap/abort tests; route and signed-query-redaction tests; checkpoint-disposition tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Confirm zero archive/candidate payload saved, no roots/attempt/session/Run, no dependency change, no approval, and no production authority.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/ancestry
3. Track 12G baseline and checkpoint disposition
4. Official release identity
5. Exact asset identity and metadata
6. Official digest status
7. Browser-HEAD interpretation
8. API asset behavior
9. Bounded-range decision
10. Runtime route classes
11. Source-authority and metadata digests
12. Files changed/deviations
13. Verification/independent review
14. Frozen authority
15. Proposed commit/PR
16. Exact next recommendation

Final verdict must be exactly one:

- `RUNTIME SOURCE AUTHORITY RESOLVED`
- `RUNTIME ASSET OFFICIALLY UNAVAILABLE`
- `BOUNDED RANGE METHOD REQUIRED`
- `FRESH RUNTIME IDENTITY CONFLICT`
- `BLOCKED BY UNRESOLVED AUTHORITY`

End exactly one:

`INTELLIGENCE TRACK 12H READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12H BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
