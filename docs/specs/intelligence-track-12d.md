Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.

# Intelligence Track 12D: SmolLM3 q4 Controlled Acquisition Plan

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12D
- **Mission:** Create and seal one immutable, operator-reviewable acquisition plan for the exact pinned `HuggingFaceTB/SmolLM3-3B-ONNX` q4 identity, including inventory, transfer, verification, quarantine, no-Run inspection, promotion, recovery, and cleanup contracts, while withholding payload transfer until the exact plan digest receives separate human approval.
- **Base commit:** The parent of the authority commit adding this specification and its execution record. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 12C merged; `patchpilot-rendering-protocol-1.0.0` sealed; controlled acquisition planning authorized in principle; acquisition, payload transfer, loading, empirical screening, selection, and production use unauthorized; no Track 12D plan digest, approval, quarantine attempt, cache mutation, or result root exists.
- **Branch:** `feat/intelligence-track-12d-acquisition-plan`
- **Change type:** Acquisition-plan architecture, immutable plan generation, operator-checkpoint contract, inventory and transfer controls, quarantine verification, no-Run inspection and load-proof prerequisites, promotion/recovery/cleanup contracts, closed schemas, deterministic validators, synthetic tests, documentation, and Repository Contracts integration. No payload transfer or model execution.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12D`
- **Recommended outcome commit:** `feat(evals): seal SmolLM3 q4 acquisition plan`

## Architectural Outcome

Track 12D must answer:

> Can one exact, immutable, fail-closed acquisition plan be prepared for the pinned SmolLM3 q4 artifact, such that a later human operator can approve or reject that exact digest before byte one is transferred?

Track 12D must:

1. Bind the exact candidate, revision, q4 artifact, rendering protocol, and response-contract governance identities.
2. Bind exactly eight required files, their paths, expected sizes, classifications, and digest requirements.
3. Bind the three available upstream Git LFS SHA-256 identities.
4. Require local streaming SHA-256 for all eight files.
5. Define canonical pinned source URLs without committing temporary signed URLs.
6. Define initial and delivery host policy, HTTPS-only redirects, redirect limits, and unexpected-host refusal.
7. Define per-file size ceilings, aggregate logical bytes, transfer timeouts, retry limits, and overwrite refusal.
8. Define a unique attempt identity and external quarantine-root requirements without creating that root.
9. Define free-space checks including historical retained artifacts and same-filesystem promotion.
10. Define transfer, verification, rejection, sealing, promotion, crash recovery, and cleanup state transitions.
11. Define no-Run graph inspection requirements after transfer and before promotion.
12. Define external-data confinement and graph-to-data linkage requirements.
13. Define no-Run ONNX Runtime v1.31.1 CPU session-creation proof after verification and before promotion.
14. Prohibit `Run`, generation, empirical screening, memory measurement, and candidate selection.
15. Produce one canonical acquisition-plan digest.
16. Produce an operator-checkpoint record in `awaiting-approval` state.
17. Stop before transfer and return the checkpoint for Principal Architect and operator approval.

Track 12D must end with exactly one disposition:

- `acquisition-plan-sealed-awaiting-operator-approval`;
- `acquisition-plan-withheld`;
- `cleanup-required-before-acquisition`;
- `new-runtime-review-required`;
- `blocked-by-unresolved-authority`.

## Governing Authority

Before editing, Cursor must reread:

- all repository `AGENTS.md` files;
- `README.md`, `SECURITY.md`, `CONTRIBUTING.md`, `NOTICE`, `LICENSE`, `.gitignore`, `pyproject.toml`, and `uv.lock`;
- protected workflows and Repository Contracts;
- artifact-cache, quarantine, verification, sealing, no-replace promotion, recovery, cleanup, and retention authority;
- hardened network, subprocess, dependency-closure, and external-runtime authority;
- Track 8A acquisition and verified-artifact records;
- Track 11A response-contract governance;
- Track 12 discovery and finalist recommendation;
- Track 12A pinned inventory, delivery, storage, license, runtime, and readiness records;
- Track 12B template evidence;
- Track 12C rendering-protocol records, execution record, and implementation review;
- every current schema, validator, CLI command, test, and relevant specification.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Candidate and Protocol Identities

### Candidate artifact

- Publisher: `HuggingFaceTB`
- Repository: `HuggingFaceTB/SmolLM3-3B-ONNX`
- Immutable revision: `583cadea149c60c0a737786f61ace5775e165d99`
- Precision: `q4`
- Format: `onnx`
- Graph: `onnx/model_q4.onnx`
- External data: `onnx/model_q4.onnx_data`

### Rendering protocol

- Version: `patchpilot-rendering-protocol-1.0.0`
- Digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`
- Canonical template SHA-256: `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`
- Fixed clock: `2026-01-01T00:00:00Z`, UTC, locale `C`
- Reasoning mode: `/no_think`
- Renderer source SHA-256: `a4c9d4eabab4a06558d512b5f2959be80f2c06e2f98f8a360b562f8787e90237`
- Supported subset identity: `6270a4391164bc456390701ebf460db0da2929ce928781b58998cde84534901f`

### Response-contract governance

- Governance version: `response-contract-governance-1.0.0`
- Mandatory empirical screen: six categories, six of six schema-valid responses
- One fully attributed candidate-output schema failure: mandatory failure
- Empirical screen passed: false

No identity may drift after plan sealing.

## Track 12A–12C Baseline

Track 12D must preserve:

- exact required logical bytes: `2,854,440,223`;
- artifact ceiling: `8,589,934,592` bytes;
- artifact headroom: `5,735,494,369` bytes;
- quarantine peak: `2,855,656,735` bytes;
- verified steady state: `2,855,591,199` bytes;
- same-filesystem rename transition/free-space floor: `7,614,409,548` bytes;
- copy transition peak: `10,468,849,771` bytes;
- copy fallback prohibited;
- runtime compatibility: `plausible-requires-load-proof`;
- pinned runtime version verified: false;
- 4,096- and 8,192-token memory status: `insufficient-evidence`;
- acquisition authorized: false;
- payload transfer authorized: false;
- empirical screen passed: false;
- selection outcome: `no-selection`;
- calibration: `not-approved`;
- comparison winner: null;
- production ready: false.

## Exact Required Inventory

The plan must contain exactly these eight files and no others:

| Path | Classification | Expected bytes | Expected upstream identity |
|---|---|---:|---|
| `onnx/model_q4.onnx` | required runtime payload | 300,023 | SHA-256 `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | required runtime payload | 2,842,501,120 | SHA-256 `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | required tokenizer payload | 11,574,059 | SHA-256 `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | required configuration | 56,919 | upstream digest unavailable; local SHA-256 mandatory |
| `chat_template.jinja` | required template evidence | 5,575 | local SHA-256 must equal `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` |
| `config.json` | required configuration | 2,056 | upstream digest unavailable; local SHA-256 mandatory |
| `special_tokens_map.json` | required configuration | 289 | upstream digest unavailable; local SHA-256 mandatory |
| `generation_config.json` | required configuration | 182 | upstream digest unavailable; local SHA-256 mandatory |

The sum must equal exactly `2,854,440,223` bytes.

## Invariants

### Planning-only Session

Track 12D must not:

- transfer or save any candidate or runtime payload byte;
- create the actual quarantine, verified, cache, or result root;
- clone the upstream repository or invoke Git LFS;
- accept gated terms or use credentials;
- load the ONNX graph;
- create an ONNX Runtime session;
- call `Run`;
- execute the tokenizer or model;
- perform memory-context measurement;
- begin the empirical schema screen;
- issue operator approval;
- mark transfer authorized;
- select the candidate;
- commit, push, open a PR, merge, publish, release, or deploy.

Synthetic transfer, validation, recovery, and state-machine tests are permitted.

### Canonical source URLs

Every source URL must:

- use `https`;
- bind repository, immutable revision, and repository-relative path;
- contain no credentials;
- contain no temporary signed query parameters;
- be reconstructible from canonical identity fields;
- reject mutable `main` and branch names.

The plan may record canonical initial URLs only. Signed delivery URLs are runtime observations and must be redacted from durable records.

### Network allowlist

The plan may allow only:

- initial host: `huggingface.co`;
- observed delivery host class including `us.aws.cdn.hf.co`, subject to exact preflight observation;
- HTTPS only;
- maximum one redirect per file unless preflight proves a different bounded route and invalidates the plan for review;
- no cookies, authentication headers, or persisted credentials;
- no HTTP downgrade;
- no unexpected host;
- no redirect loop.

Any delivery-host difference from the sealed plan stops transfer before body bytes are accepted.

### Transfer policy

The plan must define:

- serial transfer, one file at a time;
- direct streaming into a unique quarantine file;
- expected content length before body acceptance where available;
- per-file hard maximum equal to expected bytes;
- aggregate hard maximum `2,854,440,223` bytes;
- local streaming SHA-256 during transfer;
- no decompression or archive extraction;
- no partial-file reuse between attempts;
- no resume unless separately authorized and cryptographically bounded;
- no automatic retries by default;
- bounded connect, header, idle, and whole-transfer timeouts;
- process-safe file creation with no overwrite;
- fsync before sealing;
- explicit rejection and cleanup on mismatch.

Track 12D must choose exact timeout and retry values based on established repository authority. If none exists, stop for Principal Architect review rather than inventing permissive values.

### Attempt identity and roots

The plan must define an attempt ID derived from canonical plan identity and fresh entropy at execution time, while keeping the plan digest independent of local paths and entropy.

A later attempt root must:

- be external to Git and sibling repositories;
- be operator-owned;
- be mode `0700`;
- not be a symlink;
- be empty before transfer;
- use a unique nonreusable attempt identity;
- refuse existing paths and overwrite;
- reside on the same filesystem as the future verified root;
- record device identity without committing host-specific values.

No actual root is created in Track 12D.

### Free-space gate

Immediately before transfer, the later operator checkpoint must observe:

- actual free bytes;
- filesystem and device identity;
- retained historical candidate bytes;
- retained runtime bytes;
- required quarantine peak;
- required reserve;
- free-space floor of at least `7,614,409,548` bytes, or a stricter committed repository policy.

If available space is below the sealed floor, transfer remains unauthorized and a separate cleanup Session is required.

### State machine

The plan must use explicit states equivalent to:

```text
planned
→ awaiting-operator-approval
→ approved
→ transferring
→ transferred
→ verifying
→ verified-unsealed
→ inspecting
→ load-proof-pending
→ load-proof-passed
→ sealed
→ promotion-ready
→ promoted
```

Failure states must include:

```text
approval-withheld
preflight-failed
transfer-rejected
size-mismatch
upstream-identity-mismatch
local-digest-mismatch
inventory-mismatch
external-data-escape
inspection-failed
custom-operator-unresolved
provider-unresolved
load-proof-failed
seal-failed
promotion-failed
cleanup-required
```

Transitions must be monotonic, append-only in evidence, and overwrite-protected.

### Verification rules

For every file:

- path must match exactly;
- size must match exactly;
- local streaming SHA-256 is mandatory;
- upstream SHA-256 must match where available;
- template digest must match the Track 12C canonical template;
- JSON files must parse without rewriting bytes;
- inventory must contain exactly eight files;
- no symlink, hardlink escape, device file, FIFO, or socket is permitted;
- no unexpected file may be ignored.

### No-Run graph inspection

After transfer and verification, but before session creation or promotion, the later execution must inspect the graph without `Run` and record:

- parse success;
- ONNX IR and opset versions;
- graph input/output names, shapes, ranks, and dtypes;
- initializers and external-data references;
- exact external-data filename and relative-path confinement;
- no absolute path or parent traversal;
- custom domains and operators;
- quantization operators;
- KV-cache interface;
- logits output;
- dynamic dimensions;
- provider requirements;
- graph/external-data completeness.

Any unresolved custom operator, provider, path escape, or unexpected external data blocks load proof and promotion.

### No-Run load proof

The later plan may authorize session creation only after graph inspection passes.

Load proof must use:

- verified ONNX Runtime `v1.31.1`;
- `CPUExecutionProvider` only;
- exact dependency closure;
- hardened no-network isolation;
- read-only verified candidate mounts;
- no provider plugin;
- no custom-op library;
- no home, cloud, SSH, sibling, or prior-result visibility;
- model session creation only;
- `Run` prohibited and mechanically guarded;
- bounded wall time, CPU time, memory, tasks, stdout, and stderr;
- complete cleanup and cgroup telemetry.

Session creation success does not establish inference, memory suitability, schema compatibility, or selection.

### Verification seal

A seal may be generated only after:

- exact inventory and size closure;
- all local SHA-256 values;
- all available upstream identity matches;
- license and notice evidence;
- canonical template match;
- graph inspection pass;
- external-data confinement pass;
- no-Run load proof pass;
- cleanup pass;
- immutable evidence write.

The seal must bind plan digest, attempt ID, candidate identity, all file digests, graph inspection digest, runtime/load-proof digest, rendering protocol digest, and authority state.

### Promotion

Promotion must:

- occur only after a valid seal;
- use same-filesystem atomic no-replace rename;
- prohibit copy fallback;
- refuse an existing destination;
- preserve read-only artifact state;
- write promotion evidence atomically;
- never delete historical retained artifacts.

Track 12D does not authorize promotion execution.

### Crash recovery

The plan must define recovery for every active state. Recovery must:

- never infer success from file presence alone;
- validate state and digests before continuing;
- reject partial files;
- refuse reuse of consumed attempt IDs;
- preserve failure evidence;
- require operator review after ambiguous state;
- never promote after an interrupted verification without complete resealing.

### Cleanup

Cleanup authority must be attempt-scoped. It may delete only rejected or incomplete files inside the exact attempt root after identity and symlink checks. It must not delete:

- historical candidate artifacts;
- verified runtime artifacts;
- promoted candidate data;
- committed evidence;
- files outside the attempt root.

Track 12D does not perform cleanup.

### Plan digest

The canonical plan digest must cover, at minimum:

- schema and plan version;
- candidate and revision;
- exact eight-file inventory;
- expected sizes and upstream identities;
- canonical source URL identities;
- network and redirect policy;
- timeouts, retries, and size ceilings;
- free-space floor;
- attempt-root and filesystem rules;
- state machine;
- transfer and verification policy;
- graph-inspection policy;
- no-Run load-proof policy;
- seal and promotion policy;
- recovery and cleanup policy;
- rendering protocol digest;
- response-contract governance version;
- frozen authority fields.

Use the authoritative canonical digest function. The digest must exclude local paths, timestamps, host identity, fresh entropy, temporary URLs, and operator identity.

### Operator checkpoint

Track 12D must produce a checkpoint containing:

- exact plan digest;
- exact candidate and protocol identities;
- eight-file inventory, sizes, and expected upstream identities;
- canonical source URL identities;
- network and redirect allowlist;
- timeouts, retries, and limits;
- free-space floor and actual-free-space field still pending;
- proposed external roots represented abstractly, not created;
- state machine and stop conditions;
- graph inspection and load-proof boundaries;
- verification seal and promotion rules;
- recovery and cleanup rules;
- confirmation that no payload byte has transferred;
- explicit approval field `not-issued`.

The Session must stop after producing and validating this checkpoint.

### Frozen authority

Track 12D must preserve:

```text
acquisitionPlanCreated: true only after canonical plan record exists
planStatus: awaiting-operator-approval
operatorApproval: not-issued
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

Creating a plan is not acquisition authorization.

## Assumed Repository State

Before editing, Cursor must prove:

- synchronized `main` and clean authority-commit ancestry;
- Track 12C merged and review digest valid;
- protocol digest exactly `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`;
- exact finalist identity unchanged;
- Track 12A inventory and storage arithmetic unchanged;
- no Track 12D plan, approval, attempt, cache, or result root exists;
- no payload exists in Git;
- `pyproject.toml` and `uv.lock` remain unchanged;
- historical candidate and runtime artifacts remain untouched;
- production authority remains frozen.

If any assumption is false, stop.

## Allowed Change Surface

Permitted:

- this specification;
- the Track 12D execution record;
- acquisition-plan schemas and records;
- operator-checkpoint template and record;
- transfer, verification, graph-inspection, load-proof, seal, promotion, recovery, and cleanup contracts;
- deterministic plan generation and validators;
- synthetic transfer/state-machine tests;
- documentation and Repository Contracts integration.

Not permitted:

- payload transfer or graph loading;
- root creation outside test sandboxes;
- actual operator approval;
- inference or empirical screen;
- dependency changes;
- historical artifact mutation;
- candidate selection, integration, release, or deployment.

## Required Repository Additions

Create the conceptual equivalent of:

```text
docs/
├── architecture/
│   ├── smollm3-controlled-acquisition.md
│   ├── quarantine-verification-and-sealing.md
│   └── no-run-graph-and-load-proof.md
├── operations/
│   ├── smollm3-acquisition-runbook.md
│   ├── acquisition-crash-recovery.md
│   └── acquisition-attempt-cleanup.md
├── provenance/
│   └── track12d-acquisition-plan.md
├── specs/
│   └── intelligence-track-12d.md
└── execution-records/
    └── intelligence-track-12d.md

schemas/
├── smollm3-acquisition-plan.schema.json
├── acquisition-operator-checkpoint.schema.json
├── acquisition-attempt-state.schema.json
├── quarantined-inventory.schema.json
├── no-run-graph-inspection.schema.json
├── no-run-load-proof.schema.json
├── candidate-verification-seal.schema.json
├── acquisition-promotion.schema.json
└── acquisition-cleanup.schema.json

candidates/
├── authorization/
│   ├── smollm3-acquisition-plan.json
│   └── acquisition-operator-checkpoint.json
└── templates/
    ├── acquisition-attempt-state-template.json
    ├── quarantined-inventory-template.json
    ├── no-run-graph-inspection-template.json
    ├── no-run-load-proof-template.json
    ├── candidate-verification-seal-template.json
    ├── acquisition-promotion-template.json
    └── acquisition-cleanup-template.json

src/patchpilot_intelligence_evals/
├── smollm3_acquisition_plan.py
├── acquisition_operator_checkpoint.py
├── acquisition_attempt_state.py
├── quarantined_inventory.py
├── no_run_graph_inspection.py
├── no_run_load_proof.py
├── candidate_verification_seal.py
├── acquisition_promotion.py
└── acquisition_cleanup.py

tests/
├── test_smollm3_acquisition_plan.py
├── test_acquisition_operator_checkpoint.py
├── test_acquisition_attempt_state.py
├── test_quarantined_inventory.py
├── test_no_run_graph_inspection.py
├── test_no_run_load_proof.py
├── test_candidate_verification_seal.py
├── test_acquisition_promotion.py
└── test_acquisition_cleanup.py
```

Exact names may differ only to follow repository conventions. Do not create empty placeholders.

## Required Structured Records

Create closed schemas and records for:

1. acquisition plan;
2. operator checkpoint;
3. attempt state;
4. quarantined inventory;
5. no-Run graph inspection;
6. no-Run load proof;
7. verification seal;
8. promotion;
9. cleanup.

Schemas must use stable IDs, explicit versions, and `additionalProperties: false`; bind exact identities; separate plans/templates from observed evidence; prohibit secrets, signed URLs, host paths, and premature success claims; and preserve frozen authority.

## Ordered Execution Plan

### Task 1: Verify Track 12C authority and baseline

Confirm synchronized Git state, authority ancestry, exact protocol digest, finalist identity, inventory, storage arithmetic, and absence of acquisition artifacts. Record evidence.

### Task 2: Implement the closed acquisition plan

Create schemas, plan generation, exact inventory, transfer boundaries, state machine, and canonical digest. Plan must end `awaiting-operator-approval`.

### Task 3: Implement transfer and quarantine contracts

Define canonical source identities, host policy, timeouts, retries, streaming limits, unique attempt state, no-overwrite, free-space gate, and synthetic tests. Transfer no payload.

### Task 4: Implement verification and no-Run inspection contracts

Define inventory verification, local digests, graph inspection, external-data confinement, custom-op/provider checks, and synthetic fixtures.

### Task 5: Implement no-Run load proof, sealing, and promotion contracts

Define v1.31.1 CPU session-creation-only policy, mechanical Run prohibition, seal inputs, same-filesystem atomic promotion, and synthetic tests.

### Task 6: Implement recovery, cleanup, and operator checkpoint

Define crash recovery and attempt-scoped cleanup. Produce the immutable checkpoint with approval `not-issued` and no roots created.

### Task 7: Verification and independent review

Run frozen sync, Ruff, mypy, complete pytest, Track 12D validators, all merged validators, policy checks, docs checks, prohibited-artifact scan, and Git checks. Assign a fresh independent verifier.

### Task 8: Principal Architect handoff

Complete the execution record, including plan digest, checkpoint, deviations, files changed, verification, independent review, frozen authority, and proposed outcome commit. Stop before commit and before operator approval.

## Stop Conditions

Stop if:

1. Authority commit parent differs from `origin/main`.
2. Track 12C authority or protocol digest differs.
3. Exact inventory, sizes, or upstream hashes differ.
4. Transfer limits or timeouts lack committed authority.
5. Network host policy cannot be bounded.
6. Actual root creation or payload transfer would be required.
7. State transitions permit overwrite or silent reuse.
8. Graph inspection cannot fail closed on external-data escape or custom operators.
9. Load proof cannot mechanically prohibit `Run`.
10. Plan digest includes local, temporal, secret, or operator-specific data.
11. Free-space policy would require deleting historical artifacts.
12. A new runtime or dependency is required.
13. Historical evidence would need modification.
14. Work exceeds one PR-sized branch.

## Verification

Pass requires:

- `uv sync --frozen`;
- Ruff format and lint;
- strict mypy;
- complete pytest;
- Track 12C implementation-review validation;
- all Track 12D validators;
- exact inventory and sum tests;
- upstream identity tests;
- canonical URL and immutable-revision tests;
- redirect and host-policy tests;
- signed-URL redaction tests;
- timeout/retry tests;
- size and aggregate-limit tests;
- no-overwrite and unique-attempt tests;
- free-space-floor tests;
- state-machine transition tests;
- interruption and recovery tests;
- inventory closure and unexpected-file tests;
- local SHA-256 tests;
- no-symlink/path-escape tests;
- external-data confinement tests;
- graph-inspection decision tests;
- custom-op/provider block tests;
- no-Run load-proof tests;
- seal completeness and digest tests;
- atomic no-replace promotion tests;
- copy-fallback rejection tests;
- cleanup containment tests;
- plan-digest reproducibility and sensitivity tests;
- operator-checkpoint tests;
- no-transfer and no-execution tests;
- all merged validators;
- corpus, baseline, fixture, comparison, and calibration validation;
- workflow and dependency policy;
- documentation and relative links;
- prohibited-artifact scan;
- `git diff --check`;
- `git status --short --branch`.

Also confirm:

- zero payload bytes transferred;
- no external root created;
- no graph loaded;
- no model session created;
- no `Run` invoked;
- no dependency or lockfile changed;
- no operator approval issued;
- no historical artifact mutated;
- no selection or production authority introduced.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base commit, branch, and authority ancestry
3. Track 12C baseline
4. Exact plan identity and schema version
5. Plan digest
6. Exact eight-file inventory and total
7. Source URL and network policy
8. Timeout, retry, and transfer limits
9. Attempt-root and free-space policy
10. State machine
11. Verification and rejection rules
12. Graph-inspection contract
13. External-data confinement
14. No-Run load-proof contract
15. Seal and promotion contract
16. Recovery and cleanup contract
17. Operator checkpoint
18. Files changed
19. Deviations
20. Verification results
21. Independent-verifier findings
22. Dependency and artifact impact
23. Frozen authority state
24. Proposed outcome commit and PR summary
25. Exact next recommendation

Final verdict must be exactly one of:

- `ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- `ACQUISITION PLAN WITHHELD`
- `CLEANUP REQUIRED BEFORE ACQUISITION`
- `NEW RUNTIME REVIEW REQUIRED`
- `BLOCKED BY UNRESOLVED AUTHORITY`

End with exactly one:

`INTELLIGENCE TRACK 12D READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12D BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
