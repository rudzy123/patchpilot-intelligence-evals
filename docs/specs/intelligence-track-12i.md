Execution contract for this session only. It authorizes only the work it names. It is subordinate to repository security rules, accepted architecture, licensing requirements, provenance controls, and committed repository state. If those disagree, stop and report the conflict. This file is not an ADR.

# Intelligence Track 12I: Runtime and Candidate Path Decision

## Identity

- **Repository:** `patchpilot-intelligence-evals`
- **Session ID:** Intelligence Track 12I
- **Mission:** Choose the shortest safe path from the current blocked runtime-source state to useful SmolLM3 candidate evidence by comparing: waiting for the exact ONNX Runtime v1.31.1 asset, qualifying one currently available exact official runtime for SmolLM3, or reopening candidate discovery.
- **Base commit:** Parent of the authority commit adding this specification and execution record. Require `HEAD^ == origin/main` before implementation.
- **Expected state:** Track 12H merged with `runtime-asset-officially-unavailable`; runtime-source authority unsealed; failed Track 12G checkpoint non-approvable; no approval, attempt, root, payload, graph load, session, or `Run`.
- **Branch:** `docs/intelligence-track-12i-runtime-path-decision`
- **Change type:** Review-only architecture and roadmap decision using current official sources, deterministic comparison, closed decision records, focused tests, documentation, and Repository Contracts integration.
- **Recommended authority commit:** `docs(spec): define Intelligence Track 12I`
- **Recommended outcome commit:** `docs(evals): decide SmolLM3 runtime path`

## Architectural Outcome

Track 12I must answer:

> Which path gets PatchPilot to valid candidate evidence with the least additional authority, delay, and risk?

Track 12I must compare:

1. `wait-for-exact-runtime-restoration`;
2. `qualify-new-runtime-for-smollm3`;
3. `reopen-candidate-discovery`.

It must end with exactly one decision:

- `qualify-new-runtime-for-smollm3`;
- `wait-for-exact-runtime-restoration`;
- `reopen-candidate-discovery`;
- `pause-intelligence-program`;
- `blocked-by-insufficient-evidence`.

No decision authorizes acquisition, transfer, graph loading, session creation, `Run`, empirical screening, selection, integration, or production use.

## Governing Authority

Before editing, reread all repository `AGENTS.md` files; `README.md`; `SECURITY.md`; `CONTRIBUTING.md`; `NOTICE`; `LICENSE`; `.gitignore`; `pyproject.toml`; `uv.lock`; protected workflows; Repository Contracts; Track 11A; Track 12 through Track 12H specifications, execution records, authorization records, and implementation reviews; candidate discovery and runtime authority; current schemas, validators, CLI commands, and tests.

Use only first-party ONNX Runtime release metadata, release notes, compatibility documentation, execution-provider documentation, official artifact metadata, and the repository's existing SmolLM3 evidence.

Do not inspect or modify `patchpilot` or `neural-from-scratch`.

## Current Baseline

Preserve:

- SmolLM3 q4 remains the sole finalist recommended for acquisition review;
- candidate artifact routes, inventory, license, template, rendering protocol, storage, and historical isolation are closed;
- ONNX Runtime v1.31.1 exact runtime source authority is unavailable;
- Track 12G checkpoint is non-approvable and non-reusable;
- runtime-source authority is unsealed;
- no payload, root, attempt, graph, session, or `Run` exists;
- operator approval is `not-issued`;
- selection outcome is `no-selection`;
- production readiness is false.

## Decision Paths

### Path A: Wait for exact runtime restoration

Preserve the exact runtime identity and pause SmolLM3 acquisition until official source authority for v1.31.1 is restored.

Assess:

- recheck cadence and trigger;
- probability and evidence of restoration;
- cost of delay;
- identity stability;
- time to six-run schema evidence;
- risk of indefinite waiting.

### Path B: Qualify a new exact official runtime

Keep the pinned SmolLM3 q4 candidate and choose one currently available official ONNX Runtime version.

For every runtime considered, bind:

- exact tag, release ID, target commit, release state, and timestamps;
- exact first-party Linux x64 CPU archive;
- asset ID, asset name, architecture, size, content type, URLs, and official digest status;
- CPUExecutionProvider composition;
- ONNX, IR, and opset support;
- quantized operator and external-data compatibility evidence;
- dependency and isolation implications;
- official artifact availability now;
- qualification scope and residual no-Run proof;
- replacement plan requirements.

Newer-runtime backward compatibility is evidence in principle, not graph-specific proof. Do not mark load compatibility verified.

### Path C: Reopen candidate discovery

Assess whether another candidate/runtime pairing offers a materially better official offline path.

Do not perform candidate discovery. Record only the decision cost, evidence reuse, discarded candidate-specific work, and mandatory scope of a future discovery Session.

## Invariants

### Review-only and zero-payload

Track 12I must not:

- download runtime or candidate payloads;
- perform a bounded-range request;
- create an acquisition or execution plan;
- create an attempt ID or external root;
- issue operator approval;
- load a graph or create a session;
- call `Run`;
- modify historical records;
- change prompts, adapters, scorers, corpus, calibration, or candidate selection.

### Official-source hierarchy

Use:

1. Official ONNX Runtime GitHub release/API metadata.
2. Official ONNX Runtime release notes.
3. Official ONNX Runtime compatibility and execution-provider documentation.
4. Existing committed SmolLM3 evidence.

No mirrors, community packages, mutable guesses, or unofficial compatibility claims may establish a recommended path.

### Runtime landscape

Review a bounded set of currently available stable official releases. Prefer CPU-only Linux x64 artifacts and the smallest qualification distance from the existing runtime contract.

Do not pad the landscape. Analyze no more than five exact runtime releases.

### Compatibility evidence

Distinguish:

- official backward-compatibility policy;
- supported ONNX/opset/IR range;
- CPUExecutionProvider availability;
- operator-family evidence;
- graph-specific evidence;
- unobserved session-load compatibility.

A newer runtime must still pass future graph inspection and no-Run load proof.

### Deterministic comparison

Use this weighted comparison:

| Criterion | Weight |
|---|---:|
| Time to six-run schema evidence | 25 |
| Official artifact availability | 20 |
| Compatibility confidence | 20 |
| Reuse of existing SmolLM3 evidence | 15 |
| Security-boundary stability | 10 |
| Qualification cost | 10 |

Scores must be deterministic and supported by evidence. A mandatory failure overrides scoring.

### Mandatory failures

A path is ineligible if it requires:

- an unofficial mirror;
- mutable or unidentified artifacts;
- unbounded build from source;
- candidate replacement without a new discovery decision;
- payload transfer during Track 12I;
- unsupported custom operators;
- an execution provider outside CPU authority;
- reuse of a failed checkpoint;
- historical runtime reuse from age-managed storage;
- skipping graph inspection or no-Run qualification.

### Selection boundary

If `qualify-new-runtime-for-smollm3` wins, select at most one exact runtime release for a later qualification-plan Session. This is a roadmap selection, not runtime acquisition authority.

If no exact official runtime has sufficient evidence, choose another allowed decision rather than forcing Path B.

### Shortest safe path

For the selected path, define:

- next Session mission;
- authority boundary;
- acceptance criteria;
- operator checkpoints;
- what remains deferred until the mandatory six-run screen passes.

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

Before editing, prove synchronized main, clean authority ancestry, Track 12H merged, Track 12H review valid, runtime authority unsealed, failed checkpoints non-reusable, no active attempt/root/payload, dependencies unchanged, and production authority frozen. Stop on mismatch.

## Allowed Change Surface

Permitted:

- this specification and execution record;
- official runtime landscape and evidence records;
- deterministic path comparison;
- architecture decision and roadmap record;
- closed schemas, focused validators/tests, docs, and Repository Contracts integration.

Not permitted:

- payload transfer;
- runtime qualification implementation;
- acquisition-plan generation;
- candidate discovery execution;
- prompt/adapter/scorer/corpus changes;
- broad refactoring;
- historical mutation;
- selection, integration, release, or deployment.

## Required Repository Additions

Prefer consolidation and reuse generic sealed-record infrastructure:

```text
docs/
├── architecture/
│   └── smollm3-runtime-path-decision.md
├── provenance/
│   └── track12i-runtime-path-decision.md
├── specs/
│   └── intelligence-track-12i.md
└── execution-records/
    └── intelligence-track-12i.md

schemas/
├── runtime-landscape.schema.json
└── runtime-path-decision.schema.json

candidates/authorization/
├── smollm3-runtime-landscape.json
└── smollm3-runtime-path-decision.json

src/patchpilot_intelligence_evals/
└── runtime_path_decision.py

tests/
└── test_runtime_path_decision.py
```

Do not create empty placeholders or one module per narrative record.

## Ordered Execution Plan

### Task 1: Verify merged Track 12H baseline

Recompute all governing digests, confirm runtime authority remains unsealed, and prove no operational side effects.

### Task 2: Build the current official runtime landscape

Inspect no more than five stable official releases and exact Linux x64 CPU assets. Record release, artifact, digest, provider, and availability evidence.

### Task 3: Assess compatibility and qualification distance

Compare official compatibility policy, opset/IR support, CPU provider composition, quantized-operator evidence, dependency impact, and graph-specific unknowns.

### Task 4: Evaluate Path A

Score waiting for exact v1.31.1 restoration, define recheck triggers, and record delay risk.

### Task 5: Evaluate Paths B and C

Score qualifying an exact new runtime and reopening candidate discovery. Apply mandatory failures before scoring.

### Task 6: Seal the architecture decision

Select one allowed final decision, at most one future runtime, and one bounded next Session. Generate canonical decision digest.

### Task 7: Verification and independent review

Run frozen sync, Ruff, mypy, complete pytest, Track 12I validators, all merged validators, policy/docs/artifact/Git checks, and a fresh independent verifier.

### Task 8: Principal Architect handoff

Complete execution record and return evidence. Stop before outcome commit.

## Stop Conditions

Stop on authority mismatch, unavailable or conflicting official metadata, ambiguous runtime artifact identity, mandatory-failure bypass, non-deterministic scoring, payload acceptance, dependency change, historical mutation, or work exceeding one PR-sized branch.

## Verification

Pass requires frozen sync; Ruff format/lint; strict mypy; complete pytest; Track 12H review validation; all Track 12I validators; current-release metadata tests; artifact-identity tests; compatibility-classification tests; mandatory-failure tests; deterministic scoring/tie tests; one-runtime maximum tests; frozen-authority tests; all merged validators; corpus/baseline/fixture/comparison/calibration validation; workflow/dependency policy; docs/links; prohibited-artifact scan; `git diff --check`; and working-tree inspection.

Confirm zero payload, range request, attempt, root, graph, session, `Run`, approval, acquisition, selection, or production authority.

## Handoff Requirements

Return:

1. Outcome and verdict
2. Base/branch/ancestry
3. Track 12H baseline
4. Current official runtime landscape
5. Exact runtime candidates and asset identities
6. Compatibility evidence and unknowns
7. Path A assessment
8. Path B assessment
9. Path C assessment
10. Mandatory failures
11. Weighted comparison
12. Selected decision and exact runtime, if any
13. Next Session mission and acceptance criteria
14. Deferred work
15. Files changed/deviations
16. Verification/independent review
17. Frozen authority
18. Proposed commit/PR

Final verdict must be exactly one:

- `QUALIFY NEW RUNTIME FOR SMOLLM3`
- `WAIT FOR EXACT RUNTIME RESTORATION`
- `REOPEN CANDIDATE DISCOVERY`
- `PAUSE INTELLIGENCE PROGRAM`
- `BLOCKED BY INSUFFICIENT EVIDENCE`

End exactly one:

`INTELLIGENCE TRACK 12I READY FOR PRINCIPAL ARCHITECT REVIEW BEFORE COMMIT`

or:

`INTELLIGENCE TRACK 12I BLOCKED PENDING PRINCIPAL ARCHITECT REVIEW`
