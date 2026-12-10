Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing, provenance, and committed repository state. If those disagree, stop and report the conflict. This file is not an ADR.

# Intelligence Track 12K: ONNX Runtime v1.31.1 Tag Target Authority Resolution

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12K
- **Mission:** Resolve the official Git reference chain for `refs/tags/v1.31.1`, prove that the tag peels to commit `6af1a932e2286d5c58166085d24c68783033edee`, revalidate the restored release and exact Linux x64 CPU asset in the same prospective evidence set, and seal runtime-source authority only if every identity agrees.
- **Base commit:** Parent of the authority commit adding this specification and execution record. Before implementation, require `git rev-parse HEAD^` to equal `git rev-parse origin/main`.
- **Expected state:** Track 12J merged with verdict `BLOCKED BY UNRESOLVED AUTHORITY`; deciding gate `tag-commit-unresolved`; all exposed release and asset fields matched; runtime-source authority remains unsealed; no approval, attempt, root, payload, graph load, session, or `Run`.
- **Branch:** `docs/intelligence-track-12k-tag-target-authority`
- **Change type:** Final metadata-only runtime-source authority resolution, using official GitHub Git-reference, tag-object, commit-object, release, and asset metadata; sealed authority records; focused tests; documentation; and Repository Contracts integration.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12K`
- **Recommended outcome commit:** `docs(evals): seal ONNX Runtime v1.31.1 source authority`

## Architectural Outcome

Track 12K must answer:

> Does official GitHub Git metadata prove that `refs/tags/v1.31.1` resolves, directly or through a bounded annotated-tag chain, to commit `6af1a932e2286d5c58166085d24c68783033edee`, while the exact release and asset identities remain unchanged?

Track 12K must:

1. Recompute and preserve Track 12J authority and blocked evidence unchanged.
2. Query the exact official Git reference for `refs/tags/v1.31.1`.
3. Distinguish a lightweight tag from an annotated tag.
4. Peel an annotated tag through a bounded, cycle-detected chain until a commit is reached.
5. Require the final commit SHA to equal `6af1a932e2286d5c58166085d24c68783033edee`.
6. Query the exact Git commit object and record its immutable identity.
7. Revalidate release ID `424667771` and asset ID `679207935` in the same prospective evidence set.
8. Revalidate archive name, size, state, official digest, uniqueness, draft, prerelease, and release state.
9. Seal Git-reference, tag-chain, commit, release, asset, route-policy, and runtime-source authority digests only if every identity agrees.
10. Preserve Track 12H, Track 12I, Track 12J, and failed Track 12G checkpoint history unchanged.
11. Authorize only a subsequent corrected acquisition-plan update, not transfer.

Final disposition must be exactly one:

- `runtime-source-authority-sealed`;
- `tag-target-diverged`;
- `tag-object-chain-invalid`;
- `release-asset-identity-diverged`;
- `blocked-by-unresolved-authority`.

## Governing Authority

Before editing, reread all repository governance and security files; protected workflows; Repository Contracts; Track 8A; Tracks 12D through 12J specifications, execution records, authorization records, provenance, and implementation reviews; current route policy, runtime landscape, source-authority records, schemas, validators, CLI commands, and tests.

Use only official GitHub REST API endpoints and official GitHub API documentation. No HTML scraping, mirrors, package indexes, community reports, cached signed URLs, or mutable branch heads may establish authority.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Runtime Identity

- Repository: `microsoft/onnxruntime`
- Tag: `v1.31.1`
- Required ref: `refs/tags/v1.31.1`
- Required peeled commit: `6af1a932e2286d5c58166085d24c68783033edee`
- Release ID: `424667771`
- Asset: `onnxruntime-linux-x64-1.31.1.tgz`
- Asset ID: `679207935`
- Size: `11,413,655` bytes
- Official digest: `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Library: `libonnxruntime.so.1.31.1`
- Library SHA-256: `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Provider: `CPUExecutionProvider`

No substitute is permitted.

## Historical Baseline

Preserve:

- Track 12H verdict `RUNTIME ASSET OFFICIALLY UNAVAILABLE` on 2026-12-05;
- Track 12I decision `wait-for-exact-runtime-restoration`, with restoration observed and further waiting false;
- Track 12J verdict `BLOCKED BY UNRESOLVED AUTHORITY`;
- Track 12J deciding gate `tag-commit-unresolved`;
- Track 12J review digest `5bba2ed85d68b9d01c529ba3ecd20edc9e6d7c68c79dee57084c615f52eb18fa`;
- Track 12J source-authority record digest `7b610f09a3cdcf23deb5ab36487865c2e13c3458ecd98e317216c25884a477c5` describes a blocked record, not a seal;
- Track 12G checkpoint `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433` remains non-approvable and non-reusable;
- zero operational side effects.

## Invariants

### Metadata-only and zero-payload

Track 12K must not:

- request or save runtime or candidate binary payloads;
- use `Accept: application/octet-stream`;
- perform a bounded-range request;
- create an acquisition or execution plan;
- create an attempt ID, approval, staging root, quarantine root, verified root, cache, or result root;
- reuse the historical runtime;
- load a graph, create a session, or call `Run`;
- change dependencies;
- alter historical records or artifacts.

### Official endpoint set

Track 12K may query only the official metadata equivalents of:

1. `GET /repos/microsoft/onnxruntime/git/ref/tags/v1.31.1`
2. `GET /repos/microsoft/onnxruntime/git/tags/{tag_sha}` only when the previous object type is `tag`
3. `GET /repos/microsoft/onnxruntime/git/commits/{commit_sha}` for the final commit
4. `GET /repos/microsoft/onnxruntime/releases/tags/v1.31.1`
5. `GET /repos/microsoft/onnxruntime/releases/assets/679207935`

Use JSON accept and an exact supported API version. No authentication unless a public endpoint unexpectedly requires it, in which case stop.

### Reference resolution

The Git-reference response must contain:

- exact ref `refs/tags/v1.31.1`;
- object type `commit` or `tag`;
- exact object SHA;
- official object URL.

Any other ref, missing object, ambiguous response, or mutable branch lookup fails closed.

### Lightweight tag

If the ref object type is `commit`:

- the object SHA must equal the required peeled commit;
- query the commit endpoint for that exact SHA;
- no tag-object request is permitted or required.

### Annotated tag

If the ref object type is `tag`:

- query only the exact returned tag-object SHA;
- record tagger, message digest, verification status, and referenced object;
- if the referenced object type is another `tag`, peel again;
- maximum peel depth: `3` tag objects;
- maintain a visited-SHA set;
- any repeated SHA is `tag-object-chain-invalid`;
- any non-`tag`/`commit` object type is invalid;
- the terminal object must be a commit.

### Final commit proof

The terminal commit SHA must equal:

`6af1a932e2286d5c58166085d24c68783033edee`

Query the exact commit endpoint and record:

- commit SHA;
- tree SHA;
- parent SHAs;
- author/committer identities and timestamps as provenance;
- verification status and reason;
- response digest.

The mutable branch `rel-1.31.1` is corroboration only and may not substitute for tag resolution.

### Same-set release and asset revalidation

Within the same prospective evidence set, requery and require:

- release HTTP `200`;
- release ID `424667771`;
- tag `v1.31.1`;
- draft `false`;
- prerelease `false`;
- exact CPU asset appears once by name and once by ID;
- exact asset endpoint HTTP `200`;
- asset ID `679207935`;
- name `onnxruntime-linux-x64-1.31.1.tgz`;
- state `uploaded`;
- size `11,413,655`;
- official digest exact match;
- API and browser URLs consistent with repository, tag, and asset;
- no conflicting duplicate.

Because the release is not immutable, any drift blocks authority.

### Canonical evidence set

Seal one evidence-set digest binding:

- Git reference response identity;
- zero or more tag-object response identities;
- terminal commit response identity;
- release response identity;
- selected asset-list identity;
- asset response identity;
- exact retrieval order and endpoint classes;
- API version;
- zero authentication;
- zero binary body bytes.

Exclude retrieval timestamps, rate-limit headers, transient request IDs, host identity, local paths, and operator identity from canonical digests.

### Source-authority seal

Authority may be sealed only when:

- the tag chain is valid;
- the peeled commit equals the required commit;
- the commit endpoint confirms the exact commit;
- release and asset identities match concurrently;
- official digest matches;
- no duplicate asset exists;
- draft/prerelease are false;
- no binary body was accepted.

Seal:

- authority version;
- Git-reference digest;
- tag-chain digest;
- commit-metadata digest;
- release-metadata digest;
- asset-metadata digest;
- selected-asset-list digest;
- evidence-set digest;
- metadata-route-policy digest;
- future-revalidation contract digest;
- runtime-source-authority digest.

### Non-immutable revalidation

A future acquisition checkpoint must revalidate all sealed reference, commit, release, and asset identities immediately before approval. Any drift stops before body byte one.

### Historical preservation

Do not rewrite Tracks 12H, 12I, or 12J. New Track 12K authority supersedes the blocked operational state prospectively while preserving historical truth.

The failed Track 12G checkpoint remains unusable even if Track 12K succeeds.

### Next authority boundary

A successful Track 12K result authorizes one consolidated later Session to:

- bind the sealed runtime source into a replacement acquisition plan;
- run machine preflight;
- stop for operator approval;
- after approval acquire runtime and candidate;
- verify, inspect, no-Run load, seal, and promote.

Track 12K itself authorizes none of those actions.

### Frozen authority

```text
correctedAcquisitionPlanUpdateAuthorized: false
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

Before editing, prove synchronized main, clean authority ancestry, Track 12J merged, Track 12J review valid, Track 12H and 12I unchanged, Track 12G checkpoint non-reusable, no active attempt/root/payload, dependencies unchanged, and production authority frozen. Stop on mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- official Git ref/tag/commit/release/asset metadata evidence;
- tag-chain and source-authority records;
- future revalidation contract;
- consolidated schemas, validators, focused tests, documentation, and Repository Contracts integration.

Not permitted:

- binary transfer;
- acquisition-plan implementation;
- runtime qualification or graph/session execution;
- prompt, adapter, scorer, corpus, or calibration changes;
- broad refactoring;
- historical mutation;
- selection, integration, release, or deployment.

## Required Repository Additions

Prefer consolidation and reuse generic sealed-record infrastructure:

```text
docs/
├── architecture/
│   └── github-tag-target-authority.md
├── provenance/
│   └── track12k-tag-target-authority.md
├── specs/
│   └── intelligence-track-12k.md
└── execution-records/
    └── intelligence-track-12k.md

schemas/
├── git-tag-target-evidence.schema.json
└── sealed-runtime-source-authority.schema.json

candidates/authorization/
├── onnxruntime-v1311-tag-target-evidence.json
└── onnxruntime-v1311-sealed-source-authority.json

src/patchpilot_intelligence_evals/
└── runtime_tag_target_authority.py

tests/
└── test_runtime_tag_target_authority.py
```

Do not create empty placeholders or one module per narrative record.

## Ordered Execution Plan

### Task 1: Verify merged Track 12J baseline

Recompute all governing digests, confirm blocked authority and zero operational side effects.

### Task 2: Resolve the official Git reference

Query the exact tag ref and classify it as lightweight or annotated. Record canonical response identity.

### Task 3: Peel and verify the tag chain

Follow only returned tag objects with depth and cycle bounds. Query and validate the terminal commit.

### Task 4: Revalidate release and exact asset

Query release and asset metadata in the same evidence set. Confirm uniqueness and digest continuity.

### Task 5: Seal prospective runtime-source authority

Generate canonical tag, commit, release, asset, evidence-set, route-policy, revalidation, and source-authority digests.

### Task 6: Focused implementation and tests

Implement consolidated validators and tests for lightweight tags, annotated tags, nested tags, cycle/depth failure, commit divergence, asset drift, and historical stability.

### Task 7: Verification and independent review

Run frozen sync, Ruff, mypy, complete pytest, Track 12K validators, all merged validators, policy/docs/artifact/Git checks, and a fresh independent verifier.

### Task 8: Principal Architect handoff

Complete execution record and return evidence. Stop before outcome commit.

## Stop Conditions

Stop on authority mismatch, ref `404`, unexpected ref, unsupported object type, tag cycle, peel depth exceeded, commit divergence, commit endpoint mismatch, release or asset drift, duplicate asset, digest mismatch, authentication requirement, binary-body acceptance, dependency change, historical mutation, or work exceeding one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12J review validation; all Track 12K validators; lightweight/annotated/nested tag tests; cycle/depth tests; commit divergence tests; release/asset continuity tests; evidence-set digest tests; non-immutable revalidation tests; historical-stability tests; frozen-authority tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Confirm zero runtime/candidate payload, octet-stream request, range request, attempt, root, graph, session, `Run`, approval, acquisition, selection, or production authority.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/ancestry
3. Track 12J baseline
4. Official Git ref response
5. Lightweight/annotated classification
6. Complete peel chain
7. Terminal commit metadata
8. Release/asset concurrent revalidation
9. Official digest continuity
10. Evidence-set and authority digests
11. Non-immutable revalidation contract
12. Historical stability
13. Files changed/deviations
14. Verification/independent review
15. Frozen authority
16. Proposed commit/PR
17. Exact next recommendation

Final verdict must be exactly one:

- `RUNTIME SOURCE AUTHORITY SEALED`
- `TAG TARGET DIVERGED`
- `TAG OBJECT CHAIN INVALID`
- `RELEASE ASSET IDENTITY DIVERGED`
- `BLOCKED BY UNRESOLVED AUTHORITY`

End exactly one:

`INTELLIGENCE TRACK 12K READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12K BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
