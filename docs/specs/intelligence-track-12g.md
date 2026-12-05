Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.

# Intelligence Track 12G: Corrected Controlled Acquisition and No-Run Proof

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12G
- **Mission:** Revalidate the merged corrected acquisition plan on the operator host, acquire the exact digest-identical ONNX Runtime and pinned SmolLM3 q4 inventory only after explicit operator approval, verify all bytes and identities, inspect the graph without inference, prove session creation with `Run` mechanically prohibited, seal the evidence, and atomically promote the candidate.
- **Base commit:** Parent of the authority commit containing this specification and execution record. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 12F merged; corrected plan sealed and awaiting operator approval; Track 12D plan consumed and non-reusable; no active attempt, roots, payload transfer, graph load, session, or `Run`; historical candidate excluded from future sandbox; fresh digest-identical runtime required.
- **Branch:** `feat/intelligence-track-12g-controlled-acquisition`
- **Change type:** Two-stage consequential Session: read-only host preflight and operator checkpoint, followed only after exact approval by fresh runtime acquisition, candidate transfer, byte verification, no-Run graph inspection, no-Run load proof, verification sealing, atomic promotion, closeout, tests, and evidence.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12G`
- **Recommended outcome commit:** `feat(evals): acquire and verify SmolLM3 q4`

## Architectural Outcome

Track 12G must answer:

> Does the merged corrected plan remain valid on the operator host, and, after approval of the exact machine checkpoint, can the exact runtime and SmolLM3 q4 artifact be acquired, verified, inspected, loaded without `Run`, sealed, and atomically promoted?

Track 12G contains two hard phases:

1. **Pre-approval:** recompute authority; re-observe all routes with zero accepted body bytes; validate retention, historical manifests, free space, proposed roots, runtime acquisition identity, and a fresh attempt ID; produce a machine checkpoint; stop.
2. **Post-approval:** validate one explicit approval bound to the exact plan/checkpoint/attempt/roots/routes/storage/runtime identities; acquire the fresh runtime and eight candidate files; verify; inspect; no-Run load-proof; seal; promote; close.

Final disposition must be exactly one:

- `candidate-acquired-verified-and-promoted`;
- `operator-approval-withheld`;
- `preflight-failed-before-approval`;
- `acquisition-stopped-with-evidence`;
- `runtime-acquisition-failed`;
- `graph-inspection-failed`;
- `load-proof-failed`;
- `promotion-withheld`;
- `blocked-by-unresolved-authority`.

## Governing Authority

Before action, reread all repository `AGENTS.md` files; `README.md`; `SECURITY.md`; `CONTRIBUTING.md`; `NOTICE`; `LICENSE`; `.gitignore`; `pyproject.toml`; `uv.lock`; protected workflows; Repository Contracts; artifact-cache, quarantine, verification, promotion, recovery, cleanup, network, isolation, external-runtime, and cgroup authority; Track 8A; Track 11A; Track 12 through Track 12F specifications, execution records, authorization records, and implementation reviews; and all relevant schemas, validators, CLI commands, and tests.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Authorities

Track 12G must read exact values from merged Track 12F records. Before implementation proceeds, bind and record:

- corrected plan digest;
- corrected checkpoint digest;
- route-evidence digest;
- historical-integrity-policy digest;
- runtime-durability digest;
- Track 12F implementation-review digest;
- inventory digest `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`;
- rendering protocol digest `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`;
- candidate revision `583cadea149c60c0a737786f61ace5775e165d99`;
- runtime version `v1.31.1` and exact previously sealed archive/library/dependency identities.

Do not copy an unverified digest from this specification when the merged Track 12F record is authoritative. Recompute all canonical digests.

## Exact Candidate Inventory

Exactly eight files totaling `2,854,440,223` bytes:

| Path | Bytes | Expected upstream SHA-256 |
|---|---:|---|
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | 56,919 | upstream unavailable; local SHA-256 mandatory |
| `chat_template.jinja` | 5,575 | local SHA-256 must equal `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` |
| `config.json` | 2,056 | upstream unavailable; local SHA-256 mandatory |
| `special_tokens_map.json` | 289 | upstream unavailable; local SHA-256 mandatory |
| `generation_config.json` | 182 | upstream unavailable; local SHA-256 mandatory |

## Exact Runtime Boundary

Track 12F requires a fresh digest-identical ONNX Runtime. Track 12G must bind the exact historical runtime package identities from merged authority, including:

- version `v1.31.1`;
- runtime archive SHA-256;
- promoted library path identity and SHA-256;
- expected inventory and bytes;
- dependency closure digest `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`;
- `CPUExecutionProvider` only.

A newer, rebuilt, repackaged, or merely API-compatible runtime is not acceptable. If exact source delivery or digest identity cannot be bounded, stop before approval.

## Invariants

### Hard phase boundary

Before explicit operator approval:

- accepted payload body bytes: `0`;
- attempt ID may be generated but remains unconsumed;
- no attempt, quarantine, runtime staging, verified, cache, or result root may be created;
- no runtime or candidate payload transfer may start;
- no graph may be loaded;
- no session may be created;
- operator approval remains `not-issued`.

Cursor must stop after the checkpoint. Only Rudolf Musika may issue approval after Principal Architect review.

### Preflight authority

The machine checkpoint must prove:

1. all merged Track 12F and protocol digests recompute;
2. old Track 12D plan remains consumed/non-reusable;
3. all eight candidate routes and every runtime route match corrected sealed route classes using zero-body observation;
4. no signed query values are persisted;
5. expected content lengths and identities remain exact;
6. historical payload and evidence manifests remain unchanged;
7. historical candidate will not be mounted into the acquisition sandbox;
8. historical runtime will not be reused;
9. proposed candidate quarantine, fresh runtime staging, candidate verified, and runtime verified roots are outside Git/sibling repositories, absent, symlink-free, operator-controlled, and on approved filesystems;
10. candidate quarantine and verified roots share a device for atomic rename;
11. actual free space satisfies the corrected plan's floor plus fresh-runtime staging and reserve;
12. exact runtime archive and dependency identities are available for acquisition;
13. a fresh attempt ID is generated and unconsumed;
14. no dependency or tracked-payload drift exists.

Host-specific paths, free-space values, device IDs, timestamps, and entropy remain local evidence, not canonical plan inputs.

### Corrected route enforcement

Candidate routes must use the exact Track 12F route classes:

- three `lfs-payload` routes;
- five `git-metadata` routes;
- normalized identity recurrence defines a loop;
- one redirect maximum;
- exact hosts, prefixes, repository, revision, path, status, and lengths;
- no arbitrary suffix trust.

Runtime routes must be separately bound to exact official sources and identities. Every later `GET` must revalidate each hop before accepting body byte one.

### Operator checkpoint and approval

Checkpoint binds:

- all canonical digests;
- candidate and runtime inventories;
- observed route classes;
- attempt ID;
- proposed roots and same-device proof;
- actual free-space observation;
- historical manifest observations;
- sandbox mount policy;
- transfer limits and timeout policy;
- stop/cleanup boundaries.

Approval must bind the exact checkpoint digest, corrected plan digest, attempt ID, roots, routes, free-space observation, runtime identities, and timestamp. Approval is single-use and cannot be reused after any mismatch or failed attempt.

### Root creation after approval only

After approval validation, create unique roots with:

- mode `0700`;
- operator ownership;
- no symlink in path chain;
- no preexisting destination;
- no overwrite;
- no writable historical-root visibility;
- attempt state durably recorded before transfer.

### Transfer policy

Use corrected plan values and established repository constants. At minimum:

- serial transfer, one file at a time;
- HTTPS only;
- exact route revalidation before body acceptance;
- zero automatic retries;
- no resume or partial reuse;
- direct streaming to newly created quarantine files;
- exact per-file and aggregate limits;
- streaming local SHA-256;
- fsync file and directory;
- signed URLs never persisted;
- stop on first failure.

Fresh runtime and candidate inventories remain separate and each must close exactly.

### Candidate byte verification

Require exactly eight files, exact sizes, local SHA-256 for all, upstream identity matches where available, canonical template match, JSON parsing without byte rewriting, no unexpected file, and no symlink/hardlink escape/device/FIFO/socket/path escape.

Success produces only `verified-unsealed` quarantine state.

### Runtime verification

Require exact archive/library/inventory/digest matches, exact dependency closure, no unexpected provider/plugin/custom-op library, read-only verified runtime state, and immutable verification evidence.

Runtime verification does not establish candidate compatibility until the no-Run load proof succeeds.

### No-Run graph inspection

Inspect the verified-unsealed candidate without session creation. Record IR/opset, inputs/outputs, shapes/ranks/dtypes, initializers, external-data links, quantization operators, KV-cache, logits, dynamic dimensions, custom domains/operators, and provider requirements.

Only `model_q4.onnx_data` and `onnx/model_q4.onnx_data` are allowed. Path escape, unresolved custom operators/providers, or incomplete linkage stops.

### No-Run load proof

After graph inspection passes, create a session using only the freshly verified ONNX Runtime v1.31.1 and CPUExecutionProvider in hardened no-network isolation. Candidate and runtime mounts are read-only. Historical candidate is absent. No provider plugin/custom-op library. `Run` is mechanically prohibited.

Record session creation, provider list, dependency closure, cgroup telemetry, timings, stdout/stderr limits, cleanup, and absence of inference.

### Verification seal and promotion

Seal binds corrected plan/checkpoint/approval, attempt, runtime digests, candidate file digests, graph inspection, load proof, rendering protocol, historical manifest observations, cleanup result, and frozen authority.

Promotion requires seal success and same-filesystem `renameat2(RENAME_NOREPLACE)`. Existing destination fails closed. Copy fallback prohibited. Promoted roots become read-only under established repository policy. Historical artifacts are untouched.

### Stop and closeout

Stop on any approval, route, size, digest, inventory, root, storage, manifest, runtime, graph, provider, cleanup, seal, or promotion mismatch, any attempted `Run`, or inability to durably represent state.

No automatic replacement attempt. Attempt ID becomes consumed. Preserve immutable failure evidence. Cleanup is confined to the opened attempt-root identity; historical roots remain outside authority.

### No candidate execution

Track 12G must not:

- tokenize prompts;
- call `Run`;
- generate text;
- run memory qualification;
- execute the six-run screen;
- calculate weighted scores;
- select or integrate the candidate.

Promotion means artifact verification only.

### Frozen authority

Regardless of outcome:

```text
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

## Assumed Repository State

Before editing, prove synchronized main, clean authority ancestry, Track 12F merged, canonical digests valid, old plan consumed, no active attempt/root/payload, unchanged dependencies, unchanged historical manifests, and frozen authority. Stop on mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- machine preflight and approval records;
- fresh runtime and candidate acquisition execution modules;
- observed attempt, inventories, graph inspection, load proof, seal, promotion, failure, and closeout records;
- one approved external attempt and verified roots after approval;
- focused schemas, tests, docs, and Repository Contracts integration.

Not permitted:

- product prompt, adapter, scorer, corpus, or calibration changes;
- `Run` or candidate inference;
- historical record or artifact mutation;
- broad schema/validator refactoring;
- candidate selection, integration, release, or deployment.

## Required Repository Additions

Follow repository conventions and reuse Track 12D/12E contracts where safe. Prefer consolidated implementation:

```text
docs/
├── architecture/
│   └── corrected-operator-controlled-acquisition.md
├── operations/
│   ├── smollm3-track12g-acquisition.md
│   └── track12g-failure-recovery.md
├── provenance/
│   └── track12g-acquisition-evidence.md
├── specs/
│   └── intelligence-track-12g.md
└── execution-records/
    └── intelligence-track-12g.md

schemas/
├── corrected-acquisition-preflight.schema.json
├── corrected-acquisition-approval.schema.json
├── corrected-acquisition-observed-state.schema.json
└── corrected-acquisition-closeout.schema.json

candidates/authorization/
├── corrected-acquisition-preflight.json
└── corrected-acquisition-approval.json

src/patchpilot_intelligence_evals/
├── corrected_acquisition_preflight.py
└── corrected_controlled_acquisition.py

tests/
├── test_corrected_acquisition_preflight.py
└── test_corrected_controlled_acquisition.py
```

Observed external evidence remains outside Git and is represented through redacted, digest-bound records. Do not create empty placeholders.

## Ordered Execution Plan

### Task 1: Verify merged Track 12F authority

Recompute all plan, checkpoint, route, integrity, runtime, review, inventory, and protocol digests. Confirm old plan consumed and no active attempt.

### Task 2: Implement and run zero-body machine preflight

Observe all candidate and runtime routes, validate historical manifests, storage, roots, sandbox policy, runtime identity, and fresh attempt ID. Accept zero body bytes and create no root.

### Task 3: Produce checkpoint and stop

Write local machine checkpoint and redacted canonical summary with approval `not-issued`. Update execution record. End exactly `INTELLIGENCE TRACK 12G AWAITS OPERATOR APPROVAL`.

### Task 4: Validate explicit operator approval

After approval is provided, validate every binding field and single-use semantics. Create roots only after validation.

### Task 5: Acquire fresh runtime and candidate

Transfer runtime and candidate serially under sealed routes and limits. Verify inventories, sizes, digests, and immutable evidence. Stop on first failure.

### Task 6: Inspect, load-proof, seal, and promote

Perform no-Run graph inspection, no-Run session creation, verification sealing, and atomic promotion. Never call `Run`.

### Task 7: Closeout and independent verification

Create closeout; run complete verification; assign a fresh verifier independent of implementation and later review remediation.

### Task 8: Principal Architect handoff

Complete execution record and return evidence. Stop before outcome commit.

## Stop Conditions

Stop on authority mismatch, route drift, signed-query persistence, retention/manifest failure, storage/root failure, runtime identity uncertainty, approval absence/mismatch, transfer/digest/inventory failure, graph/provider uncertainty, any attempted `Run`, seal/promotion/cleanup failure, historical mutation, or work exceeding one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12F review validation; all Track 12G validators; digest and approval-binding tests; zero-body preflight tests; exact route-class tests; historical manifest/no-mount tests; root/device/free-space tests; runtime identity/acquisition tests; transfer size/digest/timeout tests; state/recovery tests; graph/external-data tests; mechanical no-Run tests; load-proof isolation tests; seal/promotion/cleanup tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Confirm no `Run`, inference, memory phase, empirical screen, selection, integration, release, or deployment.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/ancestry
3. Recomputed authority digests
4. Exact preflight checkpoint
5. Candidate and runtime route evidence
6. Historical manifest and sandbox evidence
7. Storage/root/device evidence
8. Attempt identity
9. Approval state/binding
10. Runtime acquisition and identities, if approved
11. Candidate inventory and local digests, if approved
12. Graph inspection
13. No-Run load proof
14. Seal/promotion/closeout
15. Failures/cleanup
16. Files changed/deviations
17. Verification/independent review
18. Frozen authority
19. Proposed commit/PR
20. Exact next recommendation

At pre-approval checkpoint, end exactly:

`INTELLIGENCE TRACK 12G AWAITS OPERATOR APPROVAL`

Final verdict must be exactly one of:

- `CANDIDATE ACQUIRED VERIFIED AND PROMOTED`
- `OPERATOR APPROVAL WITHHELD`
- `PREFLIGHT FAILED BEFORE APPROVAL`
- `ACQUISITION STOPPED WITH EVIDENCE`
- `RUNTIME ACQUISITION FAILED`
- `GRAPH INSPECTION FAILED`
- `LOAD PROOF FAILED`
- `PROMOTION WITHHELD`
- `BLOCKED BY UNRESOLVED AUTHORITY`

At final handoff, end exactly one:

`INTELLIGENCE TRACK 12G READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12G BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
