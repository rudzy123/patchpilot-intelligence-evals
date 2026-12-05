Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.

# Intelligence Track 12E: SmolLM3 q4 Operator Approval and Controlled Acquisition

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12E
- **Mission:** Revalidate the merged Track 12D acquisition plan on the operator host, produce a machine-specific pre-transfer checkpoint, stop for explicit human approval of the exact plan digest and attempt identity, and only after approval execute the controlled acquisition through quarantine, verification, no-Run graph inspection, no-Run load proof, sealing, and atomic promotion.
- **Base commit:** The parent of the authority commit adding this specification and execution record. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 12D merged; plan `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` sealed and awaiting operator approval; checkpoint `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240` valid; no payload transferred; no attempt root created; no operator approval issued.
- **Branch:** `feat/intelligence-track-12e-controlled-acquisition`
- **Change type:** Operator-host preflight, explicit approval checkpoint, controlled payload transfer, quarantine verification, no-Run graph inspection, no-Run load proof, verification sealing, atomic promotion, immutable closeout, tests, documentation, and Repository Contracts integration.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12E`
- **Recommended outcome commit:** `feat(evals): acquire and verify SmolLM3 q4`

## Architectural Outcome

Track 12E must answer:

> Does the merged Track 12D plan remain valid on the operator host, and, after explicit approval of the exact plan and attempt identity, can the pinned SmolLM3 q4 artifact be acquired, verified, inspected, loaded without Run, sealed, and atomically promoted under the committed security boundary?

Track 12E has two strictly separated phases:

1. **Pre-approval phase:** read-only validation and machine-specific checkpoint creation. No payload body bytes may be accepted and no attempt root may be created.
2. **Post-approval phase:** controlled execution of the exact approved plan and attempt identity. No `Run`, tokenization, generation, memory qualification, schema screening, selection, integration, or production use.

Track 12E must end with exactly one disposition:

- `candidate-acquired-verified-and-promoted`;
- `operator-approval-withheld`;
- `preflight-failed`;
- `acquisition-stopped-with-evidence`;
- `load-proof-failed`;
- `promotion-withheld`;
- `blocked-by-unresolved-authority`.

## Governing Authority

Before any action, Cursor must reread all repository `AGENTS.md` files; `README.md`; `SECURITY.md`; `CONTRIBUTING.md`; `NOTICE`; `LICENSE`; `.gitignore`; `pyproject.toml`; `uv.lock`; protected workflows; Repository Contracts; artifact-cache, quarantine, verification, promotion, recovery, cleanup, external-runtime, network, cgroup, and no-Run authority; Track 11A governance; Track 12 through Track 12D records, specifications, execution records, and implementation reviews; and all current schemas, validators, CLI commands, and tests.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Authorities

- **Plan digest:** `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`
- **Track 12D checkpoint digest:** `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`
- **Track 12D review digest:** `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199`
- **Rendering protocol digest:** `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`
- **Candidate:** `HuggingFaceTB/SmolLM3-3B-ONNX`
- **Revision:** `583cadea149c60c0a737786f61ace5775e165d99`
- **Precision/format:** `q4 / onnx`
- **Runtime:** ONNX Runtime `v1.31.1`, `CPUExecutionProvider` only

Any mismatch invalidates the Session before transfer.

## Exact Inventory

The approved inventory is exactly eight files totaling `2,854,440,223` bytes:

| Path | Bytes | Expected upstream SHA-256 |
|---|---:|---|
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | 56,919 | unavailable; local SHA-256 mandatory |
| `chat_template.jinja` | 5,575 | local SHA-256 must equal `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` |
| `config.json` | 2,056 | unavailable; local SHA-256 mandatory |
| `special_tokens_map.json` | 289 | unavailable; local SHA-256 mandatory |
| `generation_config.json` | 182 | unavailable; local SHA-256 mandatory |

## Invariants

### Phase separation

Before explicit operator approval:

- no payload body byte may be saved or accepted;
- no attempt, quarantine, verified, cache, or result root may be created;
- no graph may be loaded;
- no model session may be created;
- no transfer process may start;
- approval state remains `not-issued`.

After approval, execution is limited to the exact approved plan digest and attempt identity.

### Preflight requirements

The pre-approval checkpoint must prove:

1. all three merged digests independently recompute;
2. the exact eight-file inventory and aggregate size remain unchanged;
3. zero-body redirect preflight observes `huggingface.co` to the approved delivery host with HTTPS and no more than one redirect;
4. observed content lengths match expected sizes;
5. no authentication, cookies, or persisted signed URLs are required;
6. the retained ONNX Runtime v1.31.1 and dependency closure remain unchanged;
7. proposed quarantine and verified roots are outside Git and sibling repositories;
8. both proposed roots share the same device and have no symlink in the path chain;
9. proposed paths do not already exist;
10. available bytes are at least `7,614,409,548`;
11. historical candidate and runtime roots are read-only and outside cleanup authority;
12. a fresh attempt ID is generated but not consumed before approval;
13. `pyproject.toml` and `uv.lock` are unchanged;
14. no payload exists in Git.

Host-specific paths, device IDs, free-space values, and attempt entropy must remain outside canonical plan records. Store them only in the local execution evidence and redacted handoff.

### Operator checkpoint

The checkpoint must contain:

- merged plan, checkpoint, and review digests;
- exact candidate and rendering-protocol identities;
- inventory and upstream identities;
- observed initial and delivery hosts, statuses, redirect count, content lengths, and range support;
- actual free bytes and required floor;
- same-filesystem proof;
- proposed root safety proof;
- attempt ID;
- runtime and dependency-closure identities;
- transfer limits, state machine, stop conditions, and cleanup boundary;
- `operatorApproval: not-issued`;
- `payloadBytesTransferred: 0`.

Cursor must stop and return this checkpoint. Only Rudolf Musika may provide explicit operator approval for the exact plan digest and attempt ID after Principal Architect review.

### Approval binding

Approval must bind:

- plan digest;
- operator-checkpoint digest;
- attempt ID;
- candidate revision;
- inventory digest;
- proposed root identities;
- observed delivery route;
- free-space observation;
- runtime/dependency identities;
- approval timestamp.

Approval cannot be reused for another attempt, route, root, revision, or plan.

### Controlled transfer

After approval:

- create the unique attempt root mode `0700`, operator-owned, non-symlinked, empty, outside Git, on the approved device;
- transfer serially, one file at a time;
- use canonical immutable-revision URLs;
- HTTPS only; maximum one redirect; exact approved host route;
- no authentication or cookies;
- zero retries; no resume; no partial reuse;
- connect timeout 30 seconds; header timeout 120 seconds; idle timeout 120 seconds; whole-file timeout 2,700 seconds;
- stream directly to a newly created quarantine file with no overwrite;
- enforce exact per-file and aggregate byte ceilings;
- compute local SHA-256 during streaming;
- fsync each completed file and containing directory;
- reject and stop on route, length, size, digest, timeout, or write failure.

Signed delivery URLs must never be written to committed or durable redacted records.

### Byte verification

Before inspection:

- exactly eight expected files must exist;
- every path and size must match;
- every local SHA-256 must be recorded;
- all three upstream identities must match;
- canonical template digest must match Track 12C;
- JSON files must parse without rewriting bytes;
- symlinks, hardlinks escaping the attempt root, devices, FIFOs, sockets, unexpected files, and path escapes fail closed.

Successful byte verification advances only to `verified-unsealed` quarantine state.

### No-Run graph inspection

Inspect the verified-unsealed quarantine candidate without creating a runtime session. Record ONNX IR/opset, graph inputs and outputs, shapes/ranks/dtypes, initializers, external-data references, quantization operators, KV-cache interface, logits output, dynamic dimensions, custom domains/operators, and provider requirements.

Only `model_q4.onnx_data` and `onnx/model_q4.onnx_data` are allowed external-data locations. Absolute paths, parent traversal, colon-bearing paths, empty path segments, or any other location produce `external-data-escape`.

Any unresolved custom operator/provider or incomplete graph linkage stops before load proof.

### No-Run load proof

After inspection passes, create a session only under the verified ONNX Runtime v1.31.1, CPUExecutionProvider-only, exact dependency closure, hardened no-network isolation, read-only candidate mounts, no provider plugins, and no custom-op libraries.

`Run` must be mechanically prohibited. Record session creation, provider list, dependency closure, timing, cgroup telemetry, stdout/stderr bounds, cleanup, and absence of inference.

Success does not establish inference, memory suitability, schema compatibility, or selection.

### Verification seal and promotion

Seal only after inventory closure, all local/upstream digests, license/notice evidence, canonical template match, graph-inspection pass, external-data confinement, no-Run load-proof pass, cleanup pass, and immutable evidence write.

Promotion requires a valid seal and same-filesystem `renameat2(RENAME_NOREPLACE)`. Existing destination fails closed. Copy fallback is prohibited. Promoted artifact mode must be `0500` and evidence must be written atomically.

### Stop behavior

Stop immediately and preserve evidence on:

- approval mismatch or absence;
- route, redirect, TLS, content-length, or host mismatch;
- insufficient free space or root/device mismatch;
- existing or unsafe path;
- timeout, size, aggregate, or digest mismatch;
- inventory mismatch or unexpected file;
- path/link/device escape;
- external-data escape;
- inspection failure;
- custom operator/provider uncertainty;
- load-proof failure;
- cleanup failure;
- sealing failure;
- promotion destination conflict;
- any attempted `Run`;
- inability to represent state durably.

No automatic retry or replacement attempt is authorized.

### Recovery and cleanup

File presence never establishes success. Partial files are rejected. Consumed attempt IDs are non-reusable. Ambiguous state requires Principal Architect review. Cleanup is confined to the exact failed attempt root after identity and symlink checks. Historical candidates, runtimes, promoted data, and committed evidence are never cleanup targets.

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

Promotion is artifact verification, not candidate selection.

## Assumed Repository State

Before editing, prove synchronized `main`, clean authority ancestry, valid Track 12D review and three digests, exact inventory, no existing Track 12E attempt/approval/root, unchanged dependencies, no payload in Git, unchanged historical artifacts, and frozen production authority. Stop on any mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- machine-specific preflight and approval schemas/records;
- controlled acquisition execution modules;
- observed attempt, inventory, inspection, load-proof, seal, promotion, closeout, and failure records;
- operator checkpoint and approval validation;
- deterministic tests, documentation, and Repository Contracts integration;
- one external attempt root and one verified root only after approval.

Not permitted:

- inference or `Run`;
- empirical screening or memory qualification;
- runtime/dependency replacement;
- new candidate identity;
- historical artifact deletion;
- candidate selection, PatchPilot integration, release, or deployment.

## Required Repository Additions

Create the conceptual equivalent of:

```text
docs/
├── architecture/
│   └── operator-controlled-candidate-acquisition.md
├── operations/
│   ├── smollm3-controlled-acquisition.md
│   └── track12e-failure-recovery.md
├── provenance/
│   └── track12e-acquisition-evidence.md
├── specs/
│   └── intelligence-track-12e.md
└── execution-records/
    └── intelligence-track-12e.md

schemas/
├── acquisition-preflight.schema.json
├── acquisition-operator-approval.schema.json
├── acquisition-observed-attempt.schema.json
├── acquisition-observed-inventory.schema.json
├── acquisition-observed-graph-inspection.schema.json
├── acquisition-observed-load-proof.schema.json
├── acquisition-observed-seal.schema.json
├── acquisition-observed-promotion.schema.json
└── acquisition-closeout.schema.json

candidates/
├── authorization/
│   ├── acquisition-preflight.json
│   └── acquisition-operator-approval.json
└── templates/
    ├── acquisition-observed-attempt-template.json
    ├── acquisition-observed-inventory-template.json
    ├── acquisition-observed-graph-inspection-template.json
    ├── acquisition-observed-load-proof-template.json
    ├── acquisition-observed-seal-template.json
    ├── acquisition-observed-promotion-template.json
    └── acquisition-closeout-template.json

src/patchpilot_intelligence_evals/
├── acquisition_preflight.py
├── acquisition_operator_approval.py
├── controlled_acquisition.py
├── observed_inventory.py
├── observed_graph_inspection.py
├── observed_load_proof.py
├── observed_verification_seal.py
├── observed_promotion.py
└── acquisition_closeout.py

tests/
├── test_acquisition_preflight.py
├── test_acquisition_operator_approval.py
├── test_controlled_acquisition.py
├── test_observed_inventory.py
├── test_observed_graph_inspection.py
├── test_observed_load_proof.py
├── test_observed_verification_seal.py
├── test_observed_promotion.py
└── test_acquisition_closeout.py
```

Exact names may differ only to follow repository conventions. Do not create empty placeholders.

## Required Structured Records

Create closed schemas for preflight, operator approval, observed attempt, inventory, graph inspection, load proof, seal, promotion, and closeout. Use stable IDs, explicit versions, and `additionalProperties: false`. Separate canonical authority from machine-specific evidence. Prohibit secrets, signed URLs, unredacted host identity in committed records, inference claims, and premature success states.

## Ordered Execution Plan

### Task 1: Verify merged Track 12D authority

Validate ancestry, all three digests, inventory, protocol, dependencies, frozen authority, and absence of attempts or payloads.

### Task 2: Implement and run read-only operator-host preflight

Validate delivery route without body bytes, actual free space, filesystem identity, root safety, runtime/dependency identity, historical-artifact isolation, and fresh attempt identity. Create no root.

### Task 3: Produce the pre-transfer checkpoint and stop

Write and validate the machine-specific checkpoint with approval `not-issued` and payload bytes `0`. Update the execution record and return for Principal Architect review. Do not proceed without an explicit approval record bound to the exact plan and attempt.

### Task 4: Validate explicit operator approval

After approval is provided, validate every binding field and reject reuse or mismatch. Advance state to approved only after validation.

### Task 5: Execute controlled serial transfer and byte verification

Create the approved root, transfer exactly eight files, verify sizes and digests, close inventory, and stop on the first failure.

### Task 6: Inspect, load-proof, seal, and promote

Perform no-Run graph inspection, no-Run session creation, verification sealing, and atomic no-replace promotion. Never call `Run`.

### Task 7: Closeout and independent verification

Create immutable closeout; run complete verification; assign a fresh verifier independent of implementation and review remediation.

### Task 8: Principal Architect handoff

Complete the execution record with all evidence, deviations, files changed, verification, closeout, authority state, and proposed outcome commit. Stop before commit.

## Stop Conditions

Stop if authority digests differ; route or content metadata changes; storage/root/runtime preflight fails; approval is absent or mismatched; any payload exists before approval; any file, digest, inventory, graph, provider, cleanup, seal, or promotion check fails; `Run` is attempted; a new runtime/dependency is required; historical artifacts would be affected; or work exceeds one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12D review validation; all Track 12E validators; digest and approval-binding tests; zero-body preflight tests; root/device/free-space tests; route and signed-URL redaction tests; transfer size/digest/timeout tests; state-machine and recovery tests; graph/external-data tests; mechanical no-Run tests; load-proof isolation tests; seal/promotion tests; cleanup-containment tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Also confirm no `Run`, inference, memory phase, empirical screen, selection, integration, release, or deployment occurred.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/ancestry
3. Recomputed authority digests
4. Exact preflight checkpoint
5. Delivery-route evidence
6. Free-space and filesystem evidence
7. Root-safety evidence
8. Runtime/dependency identities
9. Attempt identity
10. Approval status and binding
11. Transfer inventory and local digests, if approved
12. Graph-inspection result
13. No-Run load-proof result
14. Seal and promotion result
15. Failure/cleanup/closeout result
16. Files changed and deviations
17. Verification and independent review
18. Frozen authority
19. Proposed commit/PR
20. Exact next recommendation

Final verdict must be exactly one of:

- `CANDIDATE ACQUIRED VERIFIED AND PROMOTED`
- `OPERATOR APPROVAL WITHHELD`
- `PREFLIGHT FAILED`
- `ACQUISITION STOPPED WITH EVIDENCE`
- `LOAD PROOF FAILED`
- `PROMOTION WITHHELD`
- `BLOCKED BY UNRESOLVED AUTHORITY`

At the pre-approval checkpoint, end with exactly:

`INTELLIGENCE TRACK 12E AWAITS OPERATOR APPROVAL`

At final handoff, end with exactly one:

`INTELLIGENCE TRACK 12E READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12E BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
