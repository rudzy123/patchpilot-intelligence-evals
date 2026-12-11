Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing, provenance, and committed repository state. If those disagree, stop and report the conflict. This file is not an ADR.

# Intelligence Track 12L: Restored-Source Controlled Acquisition and No-Run Qualification

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12L
- **Mission:** Bind the sealed ONNX Runtime v1.31.1 source authority into one replacement acquisition plan, conduct a zero-body operator-host preflight, stop for explicit approval, and only after approval acquire and verify the exact runtime and SmolLM3 q4 candidate, inspect the graph, prove session creation with `Run` prohibited, seal the evidence, and atomically promote both artifacts.
- **Base commit:** Parent of the authority commit adding this specification and execution record. Before implementation, require `git rev-parse HEAD^` to equal `git rev-parse origin/main`.
- **Expected state:** Track 12K merged with `runtime-source-authority-sealed`; all runtime Git-reference, commit, release, and asset identities closed; Track 12G checkpoint non-approvable; corrected SmolLM3 candidate routes sealed; no active approval, attempt, roots, payload, graph load, session, or `Run`.
- **Branch:** `feat/intelligence-track-12l-restored-source-acquisition`
- **Change type:** Consolidated consequential Session with a hard operator checkpoint: replacement-plan binding, machine preflight, exact runtime and candidate acquisition, verification, no-Run graph inspection, no-Run load proof, sealing, atomic promotion, closeout, tests, and evidence.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12L`
- **Recommended outcome commit:** `feat(evals): acquire and qualify SmolLM3 q4 artifacts`

## Architectural Outcome

Track 12L must answer:

> After revalidating the non-immutable runtime release and all candidate routes, can the exact runtime and SmolLM3 q4 artifacts be acquired, verified, inspected, loaded without `Run`, sealed, and atomically promoted under one approved attempt?

Track 12L has two hard phases:

1. **Pre-approval:** bind the sealed runtime source into a replacement plan; revalidate official metadata and routes; validate storage, roots, historical manifests, and isolation; generate one fresh unconsumed attempt ID; produce a machine checkpoint; stop.
2. **Post-approval:** validate Rudolf Musika's explicit approval of the exact plan/checkpoint/attempt/roots/routes/storage identities; create roots; acquire runtime and candidate; verify; inspect; no-Run load-proof; seal; promote; close out.

Final disposition must be exactly one:

- `candidate-and-runtime-verified-and-promoted`;
- `operator-approval-withheld`;
- `preflight-failed-before-approval`;
- `runtime-acquisition-failed`;
- `candidate-acquisition-failed`;
- `graph-inspection-failed`;
- `load-proof-failed`;
- `promotion-withheld`;
- `acquisition-stopped-with-evidence`;
- `blocked-by-unresolved-authority`.

## Governing Authority

Before action, reread all repository governance and security files; protected workflows; Repository Contracts; artifact-cache, quarantine, verification, promotion, recovery, cleanup, network, cgroup, external-runtime, and no-Run authority; Track 8A; Track 11A; Tracks 12D through 12K specifications, execution records, authorization records, provenance, and implementation reviews; current schemas, validators, CLI commands, and tests.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Authorities

Read exact values from merged authority and recompute them before use.

### Runtime source

- Authority version: `sealed-runtime-source-authority-1.0.0`
- Source-authority digest: `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`
- Evidence-set digest: `0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d`
- Revalidation-contract digest: `ebba3bf3edc66e84fdefb52f21373919ee5dd56c92bcb788f69acf136aa4d1bd`
- Tag: `v1.31.1`
- Tag type: lightweight
- Commit: `6af1a932e2286d5c58166085d24c68783033edee`
- Release ID: `424667771`
- Asset ID: `679207935`
- Archive: `onnxruntime-linux-x64-1.31.1.tgz`
- Archive bytes: `11,413,655`
- Archive SHA-256: `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- Library: `libonnxruntime.so.1.31.1`
- Library SHA-256: `a96f132e5eb5ca04e23a7d2fc1078fb95aa591e8d71d0f237702ece3a1e0f4ea`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Provider: `CPUExecutionProvider`

### Candidate

- Repository: `HuggingFaceTB/SmolLM3-3B-ONNX`
- Revision: `583cadea149c60c0a737786f61ace5775e165d99`
- Precision/format: `q4 / onnx`
- Inventory digest: `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`
- Files: `8`
- Logical bytes: `2,854,440,223`
- Rendering protocol digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`

## Exact Candidate Inventory

| Path | Bytes | Expected upstream SHA-256 |
|---|---:|---|
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | 56,919 | upstream unavailable; local SHA-256 mandatory |
| `chat_template.jinja` | 5,575 | `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` |
| `config.json` | 2,056 | upstream unavailable; local SHA-256 mandatory |
| `special_tokens_map.json` | 289 | upstream unavailable; local SHA-256 mandatory |
| `generation_config.json` | 182 | upstream unavailable; local SHA-256 mandatory |

## Invariants

### Hard operator checkpoint

Before explicit operator approval:

- binary body bytes accepted: `0`;
- attempt ID may be generated but remains unconsumed;
- no runtime staging, candidate quarantine, verified, cache, or result root may be created;
- no binary GET or octet-stream request may start;
- no graph may be parsed from newly acquired bytes;
- no runtime library may be loaded;
- no session may be created;
- operator approval remains `not-issued`.

Cursor must stop after producing the machine checkpoint. Only Rudolf Musika may issue approval after Principal Architect review.

### Replacement plan

Create one new replacement acquisition plan that binds:

- all Track 12K runtime-source identities and revalidation requirements;
- exact runtime archive/library/dependency identities;
- corrected candidate route classes and exact inventory;
- transfer limits, timeout policy, storage floor, root policy, state machine, verification, graph inspection, no-Run load proof, sealing, promotion, recovery, and cleanup;
- prior failed checkpoints as non-reusable;
- frozen authority fields.

The plan digest excludes host paths, free-space values, device IDs, timestamps, signed URLs, attempt entropy, and operator identity.

### Immediate non-immutable revalidation

Before checkpoint creation, revalidate through official JSON metadata:

- `refs/tags/v1.31.1` remains a lightweight tag;
- tag object type remains `commit`;
- object SHA remains the required commit;
- exact commit/tree/parent remain consistent;
- release ID/tag/target_commitish remain consistent;
- draft and prerelease remain false;
- asset ID/name/state/size/digest remain exact;
- asset uniqueness by name and ID remains one;
- no binary body accepted.

Any drift stops before checkpoint approval.

### Zero-body route preflight

Before approval, re-observe:

- five runtime metadata endpoints required by the Track 12K contract;
- runtime future binary route identity without accepting body bytes, under the sealed source policy;
- three candidate LFS routes;
- five candidate Git metadata routes.

Never persist signed query values. Route drift stops before approval.

### Machine checkpoint

Bind:

- replacement plan digest;
- runtime-source authority and revalidation results;
- candidate route evidence;
- runtime and candidate inventories;
- actual free space and required floor;
- proposed runtime staging/verified and candidate quarantine/verified roots;
- same-filesystem proofs for each promotion pair;
- parent ownership, absence, and symlink checks;
- historical payload/evidence manifest observations;
- sandbox mount and cleanup policy;
- fresh attempt ID;
- operator approval `not-issued`;
- accepted body bytes `0`.

Host-specific evidence remains local and redacted in committed records.

### Approval binding

Approval must bind the exact plan digest, checkpoint digest, attempt ID, roots, route observations, storage observation, runtime source, candidate inventory, historical manifests, and approval time. Approval is single-use and invalid after any drift.

### Root creation after approval

Create unique roots only after approval validation. Require operator ownership, mode `0700`, absent paths, symlink-free path chains, no overwrite, durable attempt state, and same-filesystem promotion pairs.

### Runtime acquisition and verification

- Use the exact official asset and approved route.
- Serial streaming; zero retries; no resume; no partial reuse.
- Enforce `11,413,655` bytes and archive SHA-256.
- Extract only within runtime staging after archive verification.
- Reject absolute paths, `..`, symlinks, hardlinks escaping staging, devices, FIFOs, sockets, and unexpected inventory.
- Verify exact runtime library SHA-256 and dependency closure.
- Verify `CPUExecutionProvider` contract and absence of unexpected provider/custom-op libraries.
- Seal a read-only verified runtime before candidate load proof.

### Candidate acquisition and verification

- Transfer exactly eight files serially under corrected route classes.
- Enforce exact per-file and aggregate sizes.
- Compute local streaming SHA-256 for all files.
- Require available upstream identities and canonical template identity.
- Parse JSON without rewriting bytes.
- Reject unexpected files and unsafe filesystem objects.
- Advance only to `verified-unsealed` quarantine state before inspection.

### No-Run graph inspection

Inspect the verified-unsealed graph without runtime session creation. Record IR/opset, graph inputs/outputs, shapes/ranks/dtypes, initializers, external-data references, quantization operators, KV-cache, logits, dynamic dimensions, custom domains/operators, and provider requirements.

Only `model_q4.onnx_data` and `onnx/model_q4.onnx_data` are permitted external-data references. Any escape, incomplete linkage, or unresolved custom operator/provider stops.

### No-Run load proof

After graph inspection passes, use only the freshly verified runtime in hardened no-network isolation. Candidate/runtime mounts are read-only; historical candidate is absent; no provider plugin or custom-op library is visible.

`Run` must be mechanically prohibited. Record session creation, provider list, dependency closure, timing, cgroup telemetry, stdout/stderr limits, cleanup, and absence of inference.

### Seal and promotion

The verification seal binds plan, checkpoint, approval, attempt, runtime identities, candidate file digests, graph inspection, load proof, rendering protocol, historical-manifest observations, and cleanup result.

Promote runtime and candidate only after their seals pass, using same-filesystem atomic no-replace operations. Existing destinations fail closed. Copy fallback is prohibited. Promoted roots become read-only under established policy.

### Failure and cleanup

Stop on first mismatch. No automatic retry or replacement attempt. Consume the attempt ID. Preserve immutable failure evidence. Cleanup is confined to the opened attempt-root identity and never includes historical or promoted artifacts.

### No candidate execution

Track 12L must not tokenize prompts, call `Run`, generate text, perform memory qualification, execute the six-run screen, score, select, integrate, publish, release, or deploy the candidate.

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

Before editing, prove synchronized main, clean authority ancestry, Track 12K merged and valid, all historical tracks unchanged, no active attempt/root/payload, dependencies unchanged, and production authority frozen. Stop on mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- replacement plan, preflight, approval, observed attempt, inventories, inspection, load-proof, seal, promotion, failure, and closeout records;
- consolidated runtime/candidate acquisition implementation;
- one approved external attempt and verified roots after approval;
- focused schemas, tests, documentation, and Repository Contracts integration.

Not permitted:

- prompt/adapter/scorer/corpus/calibration changes;
- candidate inference or `Run`;
- historical mutation;
- broad refactoring;
- selection, integration, release, or deployment.

## Required Repository Additions

Follow repository conventions and reuse existing acquisition contracts. Prefer consolidation:

```text
docs/
├── architecture/
│   └── restored-source-controlled-acquisition.md
├── operations/
│   ├── track12l-controlled-acquisition.md
│   └── track12l-failure-recovery.md
├── provenance/
│   └── track12l-acquisition-evidence.md
├── specs/
│   └── intelligence-track-12l.md
└── execution-records/
    └── intelligence-track-12l.md

schemas/
├── restored-source-acquisition-plan.schema.json
├── restored-source-preflight.schema.json
├── restored-source-approval.schema.json
└── restored-source-acquisition-closeout.schema.json

candidates/authorization/
├── restored-source-acquisition-plan.json
├── restored-source-preflight.json
└── restored-source-approval.json

src/patchpilot_intelligence_evals/
├── restored_source_preflight.py
└── restored_source_controlled_acquisition.py

tests/
├── test_restored_source_preflight.py
└── test_restored_source_controlled_acquisition.py
```

Observed external evidence remains outside Git and is represented through redacted digest-bound records. Do not create empty placeholders.

## Ordered Execution Plan

### Task 1: Verify merged Track 12K authority

Recompute all source, candidate, protocol, and historical digests. Confirm zero active attempt and operational authority.

### Task 2: Generate replacement plan and run machine preflight

Bind Track 12K source authority, revalidate non-immutable metadata, observe routes with zero body bytes, validate storage/roots/historical manifests, and generate an unconsumed attempt ID.

### Task 3: Produce checkpoint and stop

Write local machine checkpoint and redacted canonical summary. End exactly `INTELLIGENCE TRACK 12L AWAITS OPERATOR APPROVAL`.

### Task 4: Validate explicit operator approval

After approval is provided, validate every binding field and single-use semantics. Create roots only after validation.

### Task 5: Acquire and verify runtime and candidate

Transfer runtime and candidate serially. Verify archive, extraction, library, dependency closure, candidate files, inventory, and immutable evidence.

### Task 6: Inspect, load-proof, seal, and promote

Perform no-Run graph inspection, no-Run session creation, sealing, and atomic promotion. Never call `Run`.

### Task 7: Closeout and independent verification

Create immutable closeout; run complete verification; assign a fresh verifier independent of implementation and later review remediation.

### Task 8: Principal Architect handoff

Complete execution record and return evidence. Stop before outcome commit.

## Stop Conditions

Stop on authority drift, revalidation mismatch, route drift, signed-query persistence, storage/root/manifest failure, approval absence/mismatch, runtime or candidate transfer/digest/inventory failure, unsafe extraction, graph/provider uncertainty, any attempted `Run`, seal/promotion/cleanup failure, historical mutation, or work exceeding one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12K review validation; all Track 12L validators; plan/checkpoint/approval-binding tests; non-immutable revalidation tests; route and redaction tests; root/device/free-space tests; runtime archive/extraction/library/dependency tests; candidate transfer/digest/inventory tests; state/recovery tests; graph/external-data tests; mechanical no-Run tests; load-proof isolation tests; seal/promotion/cleanup tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Confirm no `Run`, inference, memory phase, empirical screen, selection, integration, release, or deployment.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/ancestry
3. Recomputed authority digests
4. Replacement plan identity
5. Preflight checkpoint
6. Runtime and candidate route observations
7. Storage/root/device evidence
8. Historical-manifest and sandbox evidence
9. Attempt ID and approval state
10. Runtime acquisition and verification
11. Candidate inventory and local digests
12. Graph inspection
13. No-Run load proof
14. Seal, promotion, recovery, and closeout
15. Files changed/deviations
16. Verification/independent review
17. Frozen authority
18. Proposed commit/PR
19. Exact next recommendation

At pre-approval checkpoint, end exactly:

`INTELLIGENCE TRACK 12L AWAITS OPERATOR APPROVAL`

Final verdict must be exactly one:

- `CANDIDATE AND RUNTIME VERIFIED AND PROMOTED`
- `OPERATOR APPROVAL WITHHELD`
- `PREFLIGHT FAILED BEFORE APPROVAL`
- `RUNTIME ACQUISITION FAILED`
- `CANDIDATE ACQUISITION FAILED`
- `GRAPH INSPECTION FAILED`
- `LOAD PROOF FAILED`
- `PROMOTION WITHHELD`
- `ACQUISITION STOPPED WITH EVIDENCE`
- `BLOCKED BY UNRESOLVED AUTHORITY`

At final handoff, end exactly one:

`INTELLIGENCE TRACK 12L READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12L BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
