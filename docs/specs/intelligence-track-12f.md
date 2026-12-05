Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree with this specification, stop and report the conflict. This file is not a checkpoint and is not an ADR.

# Intelligence Track 12F: Corrected SmolLM3 Acquisition Plan

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12F
- **Mission:** Replace the consumed Track 12D acquisition plan with one corrected, candidate-bound plan that incorporates all eight zero-body route observations, separates redirect loops from route-policy failures, decomposes historical-root integrity into effective controls, makes pre-approval failure legal, removes host-specific execution constants, decides runtime durability, and ends with a new sealed plan and operator checkpoint. No payload transfer occurs.
- **Base commit:** Parent of the authority commit containing this specification and execution record. Before implementation, `git rev-parse HEAD^` must equal `git rev-parse origin/main`.
- **Expected repository state:** Track 12E merged with verdict `PREFLIGHT FAILED`; no attempt ID, roots, payload transfer, graph load, session, or `Run`; Track 12D plan remains sealed historical evidence but is non-reusable; SmolLM3 q4 remains unacquired, unexecuted, unselected, and not production ready.
- **Branch:** `feat/intelligence-track-12f-corrected-acquisition-plan`
- **Change type:** Consolidated review-only plan correction. It includes route observation, route-class policy, loop semantics, historical-integrity policy, state-machine correction, runtime-durability decision, current workflow-governance read-back where already authorized, replacement plan/checkpoint generation, validators, focused tests, documentation, and Repository Contracts integration.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12F`
- **Recommended outcome commit:** `feat(evals): seal corrected SmolLM3 acquisition plan`

## Architectural Outcome

Track 12F must answer:

> Can a replacement SmolLM3 q4 acquisition plan be sealed prospectively from complete zero-body route evidence and effective historical-integrity controls, without weakening artifact identity, operator approval, isolation, recovery, or promotion safety?

Track 12F must:

1. Recompute and preserve Track 12D and Track 12E evidence unchanged.
2. Mark Track 12D plan digest `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` consumed and non-reusable.
3. Perform one bounded zero-body observation of all eight pinned URLs before sealing the replacement plan.
4. Capture normalized route identities and redacted path shapes, never signed query values.
5. Define separate `lfs-payload` and `git-metadata` route classes.
6. Define redirect loops as revisits of a normalized canonical request identity, not same-host recurrence.
7. Use distinct failure codes for loop, limit, route class, host, scheme, and path identity.
8. Replace the historical-root write-bit gate with payload, evidence, mount-visibility, and cleanup-scope controls.
9. Add a legal pre-approval preflight-failure state.
10. Remove host paths, authority commit pins, and delivery-host assumptions from executable module constants and bind them through validated records or invocation inputs.
11. Decide whether to reuse the retained verified runtime under a durability guarantee or require a fresh digest-identical runtime acquisition later.
12. Correct the current workflow-governance index only through its established read-back mechanism; do not rewrite historical records.
13. Seal one replacement acquisition-plan digest and one operator checkpoint with approval `not-issued`.
14. Stop before attempt creation, root creation, transfer, graph loading, session creation, or `Run`.

Final disposition must be exactly one:

- `corrected-acquisition-plan-sealed-awaiting-operator-approval`;
- `replacement-plan-withheld`;
- `runtime-durability-resolution-required`;
- `retention-action-required-before-plan`;
- `blocked-by-unresolved-authority`.

## Accepted Alignment Findings

Track 12F incorporates these accepted findings from the independent alignment review:

- preserve closed output authority, failure attribution, hardened execution, immutable artifact identity, atomic promotion, operator checkpoints, zero-body preflight, and protected CI;
- reduce ceremony prospectively and do not create a new schema or validator merely to restate constants;
- keep Track 12F as one consolidated corrected-plan Session rather than splitting route, integrity, state-machine, and plan generation into micro-Sessions;
- keep acquisition execution separate because it transfers approximately 2.85 GB and creates external artifact state;
- defer product prompt, candidate-neutral screen executor, scorer, corpus, calibration, comparison, and selection work;
- do not change the Track 12D plan or rerun Track 12E;
- do not use host-level recursive chmod as the primary historical-integrity control.

## Governing Authority

Before editing, Cursor must reread all repository `AGENTS.md` files; `README.md`; `SECURITY.md`; `CONTRIBUTING.md`; `NOTICE`; `LICENSE`; `.gitignore`; `pyproject.toml`; `uv.lock`; protected workflows; Repository Contracts; artifact-cache, quarantine, verification, promotion, recovery, cleanup, network, isolation, and external-runtime authority; Track 8A; Track 11A; Track 12 through Track 12E specifications, execution records, authorization records, and implementation reviews; current workflow-governance read-back instructions; and all relevant schemas, validators, CLI commands, and tests.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Bound Candidate and Protocol

- Repository: `HuggingFaceTB/SmolLM3-3B-ONNX`
- Revision: `583cadea149c60c0a737786f61ace5775e165d99`
- Precision/format: `q4 / onnx`
- Inventory digest: `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`
- Inventory: exactly eight files, `2,854,440,223` bytes
- Rendering protocol: `patchpilot-rendering-protocol-1.0.0`
- Rendering digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`
- Response governance: `response-contract-governance-1.0.0`
- Existing runtime: ONNX Runtime `v1.31.1`, attempt `rp-c2fe1c88f694fc1e`, dependency closure `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`

No candidate, revision, precision, inventory, template, or protocol identity may drift.

## Historical Authority

The following remain immutable historical evidence:

- Track 12D plan: `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`
- Track 12D checkpoint: `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`
- Track 12D review: `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199`
- Track 12E local checkpoint: `2d712d15ef091510f885b4f93d6c10225d5f9aa04aa7fd979d2be6b483b80550`
- Track 12E review: `104fb65939e57d31c3c8326b1e6df534974cf173ec5a5e49aafac11dd1f6fe92`
- Track 12E verdict: `PREFLIGHT FAILED`
- Track 12E accepted body bytes: `0`

Track 12F must record the Track 12D plan as consumed and non-reusable without modifying its record or digest.

## Invariants

### Review-only and zero-payload

Track 12F must not:

- accept or save payload body bytes;
- create attempt, quarantine, verified, cache, or result roots;
- issue an attempt ID or operator approval;
- load the graph, create a model session, or call `Run`;
- change historical file permissions, contents, locations, or timestamps;
- install a new runtime or dependency;
- create or execute the empirical screen;
- select, integrate, publish, release, or deploy a candidate.

### Complete route observation before sealing

Use `HEAD` or an equivalent zero-body method for all eight exact immutable-revision URLs. Record for each file:

- artifact class;
- initial normalized request identity;
- each normalized redirect identity;
- status code sequence;
- terminal host and response;
- redacted `Location` path shape;
- repository, 40-hex revision, and artifact-path preservation;
- content length;
- range support;
- ETag or linked identity where available;
- accepted body bytes: zero.

No canonical plan may be sealed unless every route class has complete evidence.

### URL normalization and loop detection

Normalize for security comparison using:

- lowercase scheme and host;
- effective port;
- dot-segment-free path;
- exact query for in-memory comparison only;
- fragment removed.

A redirect loop is a revisit of a normalized URL identity already present in the same file's chain. Temporary credentials and signed query values must never be persisted. The durable record may retain a redacted query-shape classification only.

Failure codes must be distinct:

- `redirect-loop`;
- `redirect-limit`;
- `route-class-mismatch`;
- `unexpected-host`;
- `scheme-downgrade`;
- `path-identity-mismatch`;
- `content-length-mismatch`;
- `terminal-status`.

### Route classes

#### LFS payload route

Applies only to:

- `onnx/model_q4.onnx`;
- `onnx/model_q4.onnx_data`;
- `tokenizer.json`.

Requirements:

- immutable `huggingface.co` origin URL;
- HTTPS only;
- one redirect maximum;
- terminal CDN host must match the exact zero-body observation sealed in the replacement plan;
- terminal status `200`;
- exact content length;
- path identity and upstream identity preserved;
- no auth, cookies, or stored signed URL.

#### Git metadata route

Applies only to:

- `tokenizer_config.json`;
- `chat_template.jinja`;
- `config.json`;
- `special_tokens_map.json`;
- `generation_config.json`.

Requirements:

- immutable `huggingface.co` origin URL;
- HTTPS only;
- one same-host `307` maximum when observed and sealed;
- terminal host exactly `huggingface.co`;
- terminal status `200`;
- repository, revision, and artifact path must remain bound;
- exact content length;
- no auth, cookies, or persisted signed URL.

No route class may authorize arbitrary subdomains or suffix matching.

### HEAD evidence versus GET authority

A zero-body observation informs the sealed plan but does not guarantee execution. A later GET must revalidate every hop against the same route class before body acceptance. Any route drift stops before accepting body bytes and requires review.

### Historical-integrity policy

Replace the `any write bit` gate with all of these:

1. **Payload integrity:** recompute and compare retained payload manifests and digests before and after the Session.
2. **Evidence integrity:** recompute or validate seals, journals, receipts, and rejection records against committed or sealed identities.
3. **Process visibility:** the historical LFM2.5 candidate root is not mounted into the acquisition sandbox; the retained runtime is mounted read-only only if selected for reuse.
4. **Write-denial:** acquisition and cleanup code has no writable file descriptor or path authority for historical roots.
5. **Cleanup confinement:** cleanup is bound to the new attempt root's opened directory identity and cannot traverse outside it.
6. **Host permissions:** recorded as observation only, not the pass/fail criterion.

Do not chmod, touch, move, rewrite, or delete historical evidence.

### Runtime durability decision

Track 12F must choose exactly one:

- `reuse-retained-runtime-with-durability-control`; or
- `fresh-digest-identical-runtime-required`.

Reuse is allowed only if:

- runtime package and promoted library identities match prior authority;
- dependency closure matches;
- retention risk is explicitly controlled outside `/var/tmp` age-based cleanup or the runtime is in a durable governed location;
- later acquisition sandbox sees the runtime read-only;
- no historical candidate root is mounted.

If durability cannot be proven without mutation or unsupported host changes, choose a fresh digest-identical runtime for Track 12G and include it in the replacement plan's acquisition boundary. Do not copy or acquire it in Track 12F.

### Retention prerequisite

Before sealing, record the operator's read-only tmpfiles findings. If the selected runtime or required evidence is exposed to imminent age-based deletion and no accepted host policy protects it, disposition must be `retention-action-required-before-plan`.

Do not modify tmpfiles policy in this Session unless a separately approved host action already exists.

### State-machine correction

The replacement state machine must distinguish:

```text
planned
→ awaiting-operator-approval
```

with legal pre-approval terminal outcomes:

```text
approval-withheld
preflight-failed-before-approval
retention-precondition-failed
```

Only after approval may execution enter:

```text
approved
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

Do not reinterpret historical Track 12D state names.

### Candidate-neutral parameterization

Executable plan and preflight code must receive through validated records or invocation inputs:

- candidate identity;
- authority commit or merged-state proof;
- route classes;
- inventory;
- root policy;
- runtime binding;
- output record location.

Do not hard-code host paths, commit SHAs, retained attempt IDs, or delivery hosts in reusable source modules. Candidate-bound values belong in candidate binding or plan records.

### Workflow-governance correction

If the repository's existing read-back procedure can update the current workflow-governance index without rewriting historical records, Track 12F may record the active ruleset state and exact observed ruleset identity. Otherwise, record a residual only. Do not weaken required checks or approval rules.

### Replacement plan

The new plan must include:

- new schema/plan version;
- exact candidate and protocol identities;
- exact inventory and hashes;
- complete observed route classes;
- loop semantics and failure-code taxonomy;
- transfer limits and timeouts;
- historical-integrity controls;
- runtime durability decision;
- root, free-space, state-machine, verification, inspection, no-Run, seal, promotion, recovery, and cleanup contracts;
- old plan disposition: consumed/non-reusable;
- frozen authority fields.

The canonical digest must exclude host paths, timestamps, device IDs, free-space observations, signed URLs, fresh entropy, and operator identity.

### Operator checkpoint

Create a replacement checkpoint in `awaiting-operator-approval` with:

- new plan digest;
- old plan consumed status;
- route-evidence digest;
- route-class table;
- runtime decision;
- historical-integrity policy;
- actual free space and proposed roots still pending;
- `operatorApproval: not-issued`;
- `payloadTransferAuthorized: false`;
- `attemptId: not-issued`.

Stop after checkpoint validation.

### Frozen authority

Regardless of outcome:

```text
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

## Assumed Repository State

Before editing, prove synchronized `main`; clean authority ancestry; Track 12E merged; all Track 12D/12E digests unchanged; no active attempt/root/payload; no dependency drift; historical artifacts unchanged; no Track 12F plan exists; and production authority remains frozen. Stop on any mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- generic route-policy and normalization modules;
- historical-integrity policy and validators;
- runtime-durability decision;
- corrected pre-approval state machine;
- parameterized preflight and plan generation;
- replacement plan, checkpoint, and consumed-plan record;
- bounded zero-body route evidence;
- current workflow-governance index through established read-back authority;
- schemas, targeted tests, documentation, and Repository Contracts integration.

Not permitted:

- payload transfer or root creation;
- inference, graph load, session creation, or `Run`;
- broad schema/validator consolidation;
- product prompt, adapter, scorer, corpus, or calibration changes;
- historical-record mutation;
- candidate selection, integration, or deployment.

## Required Repository Additions

Follow repository conventions, but prefer a consolidated set rather than one module per narrative record. Create the conceptual equivalent of:

```text
docs/
├── architecture/
│   ├── artifact-route-classes.md
│   └── historical-artifact-integrity.md
├── operations/
│   └── smollm3-corrected-acquisition-plan.md
├── provenance/
│   └── track12f-corrected-plan.md
├── specs/
│   └── intelligence-track-12f.md
└── execution-records/
    └── intelligence-track-12f.md

schemas/
├── acquisition-route-evidence.schema.json
├── corrected-acquisition-plan.schema.json
├── corrected-operator-checkpoint.schema.json
└── historical-integrity-policy.schema.json

candidates/authorization/
├── track12d-plan-disposition.json
├── smollm3-corrected-acquisition-plan.json
├── corrected-acquisition-operator-checkpoint.json
└── smollm3-runtime-durability.json

src/patchpilot_intelligence_evals/
├── acquisition_route_policy.py
├── historical_integrity.py
└── corrected_acquisition_plan.py

tests/
├── test_acquisition_route_policy.py
├── test_historical_integrity.py
└── test_corrected_acquisition_plan.py
```

Do not create empty placeholders. Reuse an existing generic sealed-record schema or review builder when safe.

## Ordered Execution Plan

### Task 1: Verify authority and retention prerequisite

Validate Track 12E merged state, all governing digests, no active attempt, and operator-provided tmpfiles evidence. Decide whether retention action blocks plan sealing.

### Task 2: Observe all eight routes at zero body

Record normalized and redacted route evidence for each exact pinned URL. Accept zero body bytes. Stop on auth, cookie, route ambiguity, missing size, unexpected redirect depth, or identity mismatch.

### Task 3: Implement route classes and state correction

Implement candidate-bound route classes, normalized loop detection, distinct failure codes, and pre-approval failure states. Add focused regression tests using the observed Track 12E route table.

### Task 4: Implement effective historical-integrity controls

Implement digest-manifest verification, evidence-identity checks, historical-candidate no-mount assertion, retained-runtime read-only binding, and attempt-root cleanup confinement. Host write bits remain observational.

### Task 5: Decide runtime durability and parameterize reusable code

Remove host paths, commit pins, and delivery hosts from reusable source constants. Seal the runtime decision and any later Track 12G prerequisite.

### Task 6: Generate replacement plan and checkpoint

Mark the Track 12D plan consumed/non-reusable. Generate the new canonical plan digest and checkpoint with approval `not-issued`. Stop before transfer.

### Task 7: Verification and independent review

Run frozen sync, Ruff, mypy, complete pytest, Track 12F validators, all merged validators, policy checks, docs checks, prohibited-artifact scan, and Git checks. Assign a fresh independent verifier.

### Task 8: Principal Architect handoff

Complete the execution record with route evidence, runtime decision, replacement digests, deviations, files changed, verification, frozen authority, and proposed commit/PR. Stop before commit.

## Stop Conditions

Stop if authority digests differ; retention evidence shows imminent unmitigated loss; route evidence is incomplete or ambiguous; route classes require suffix-wide trust; loop normalization is nondeterministic; historical integrity requires chmod or mutation; runtime durability cannot be resolved; reusable code still requires host constants; replacement digest contains machine-specific data; old plan is not made non-reusable; a body byte is accepted; a root/attempt is created; or work exceeds one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12E review validation; all Track 12F validators; route normalization and revisit tests; route-class positive/negative tests for all eight paths; distinct failure-code tests; zero-body and signed-query-redaction tests; historical payload/evidence manifest tests; no-mount and read-only-runtime tests; cleanup-containment tests; pre-approval state-transition tests; runtime-durability tests; no-host-constant tests; old-plan-consumed tests; replacement-digest reproducibility/sensitivity tests; checkpoint tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Also confirm zero payload bytes; no root, attempt ID, graph load, session, `Run`, dependency change, historical mutation, operator approval, selection, or production authority.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/authority ancestry
3. Track 12E and old-plan baseline
4. Retention/tpmfiles decision
5. Eight-file route evidence
6. URL normalization and loop rule
7. Route classes and failure codes
8. Historical-integrity policy
9. Runtime-durability decision
10. Parameterization changes
11. Workflow-governance read-back result
12. Old-plan disposition
13. Replacement plan/checkpoint digests
14. Files changed and deviations
15. Verification and independent review
16. Frozen authority
17. Proposed commit/PR
18. Exact next recommendation

Final verdict must be exactly one of:

- `CORRECTED ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- `REPLACEMENT PLAN WITHHELD`
- `RUNTIME DURABILITY RESOLUTION REQUIRED`
- `RETENTION ACTION REQUIRED BEFORE PLAN`
- `BLOCKED BY UNRESOLVED AUTHORITY`

End with exactly one:

`INTELLIGENCE TRACK 12F READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12F BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
