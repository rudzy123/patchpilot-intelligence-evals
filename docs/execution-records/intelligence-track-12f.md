# Intelligence Track 12F Execution Record

## Record Status

- **Session:** Intelligence Track 12F
- **Specification:** `docs/specs/intelligence-track-12f.md`
- **Branch:** `feat/intelligence-track-12f-corrected-acquisition-plan`
- **Status:** `pending`
- **Final verdict:** `pending`
- **Principal Architect review:** `pending`
- **Canonical review digest:** `pending`

Allowed states: `pending`, `passed`, `failed`, `blocked`, `withheld`, `not-applicable`, `superseded`.

## 1. Authority and Ancestry

| Evidence | Expected | Observed | Status |
|---|---|---|---|
| Repository root | `patchpilot-intelligence-evals` | pending | pending |
| Main synchronized before branch | true | pending | pending |
| Authority commit parent equals origin/main | true | pending | pending |
| Track 12E merged | true | pending | pending |
| Track 12D plan digest | `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` | pending | pending |
| Track 12D checkpoint digest | `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240` | pending | pending |
| Track 12D review digest | `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199` | pending | pending |
| Track 12E checkpoint digest | `2d712d15ef091510f885b4f93d6c10225d5f9aa04aa7fd979d2be6b483b80550` | pending | pending |
| Track 12E review digest | `104fb65939e57d31c3c8326b1e6df534974cf173ec5a5e49aafac11dd1f6fe92` | pending | pending |
| Dependency/lockfile baseline | unchanged | pending | pending |

## 2. Accepted Alignment Findings

| Finding | Track 12F treatment | Evidence | Status |
|---|---|---|---|
| Preserve core safety controls | required | pending | pending |
| Consolidate route/integrity/state/plan correction | in one Session | pending | pending |
| Avoid new narrative-only schema machinery | required | pending | pending |
| Keep acquisition execution separate | required | pending | pending |
| Defer prompt/scorer/corpus work | required | pending | pending |
| Parameterize candidate and host bindings | required | pending | pending |

## 3. Retention and Tmpfiles Evidence

- Applicable `/var/tmp` rule: `pending`
- Cleanup timer: `pending`
- Earliest relevant eligibility date: `pending`
- Runtime/evidence exposed: `pending`
- Existing host protection: `pending`
- Retention decision: `pending`
- Plan sealing blocked: `pending`
- Files touched/moved/chmodded: `none`

## 4. Eight-File Zero-Body Route Evidence

| Path | Class | Initial identity | Status chain | Terminal host | Terminal status | Length | Range | Path preserved | Body bytes | Result |
|---|---|---|---|---|---:|---:|---|---|---:|---|
| `onnx/model_q4.onnx` | LFS payload | pending | pending | pending | pending | 300,023 | pending | pending | 0 | pending |
| `onnx/model_q4.onnx_data` | LFS payload | pending | pending | pending | pending | 2,842,501,120 | pending | pending | 0 | pending |
| `tokenizer.json` | LFS payload | pending | pending | pending | pending | 11,574,059 | pending | pending | 0 | pending |
| `tokenizer_config.json` | Git metadata | pending | pending | pending | pending | 56,919 | pending | pending | 0 | pending |
| `chat_template.jinja` | Git metadata | pending | pending | pending | pending | 5,575 | pending | pending | 0 | pending |
| `config.json` | Git metadata | pending | pending | pending | pending | 2,056 | pending | pending | 0 | pending |
| `special_tokens_map.json` | Git metadata | pending | pending | pending | pending | 289 | pending | pending | 0 | pending |
| `generation_config.json` | Git metadata | pending | pending | pending | pending | 182 | pending | pending | 0 | pending |

- Route-evidence digest: `pending`
- Credentials/cookies used: `false`
- Signed query persisted: `false`
- Total accepted body bytes: `0`

## 5. Route Policy

- URL normalization version: `pending`
- Loop definition: `pending`
- Redirect limit: `pending`
- LFS route class sealed: `pending`
- Git metadata route class sealed: `pending`
- Route suffix-wide trust: `false`
- GET must revalidate before body acceptance: `pending`

### Failure Codes

| Code | Defined | Tested | Notes |
|---|---|---|---|
| `redirect-loop` | pending | pending | revisit only |
| `redirect-limit` | pending | pending | pending |
| `route-class-mismatch` | pending | pending | pending |
| `unexpected-host` | pending | pending | pending |
| `scheme-downgrade` | pending | pending | pending |
| `path-identity-mismatch` | pending | pending | pending |
| `content-length-mismatch` | pending | pending | pending |
| `terminal-status` | pending | pending | pending |

## 6. Historical Integrity

| Control | Required | Observed/implemented | Status |
|---|---|---|---|
| Payload manifest unchanged | true | pending | pending |
| Seal/journal/receipt manifest unchanged | true | pending | pending |
| Historical candidate mounted | false | pending | pending |
| Historical runtime mounted read-only if reused | true | pending | pending |
| Acquisition write authority over historical roots | false | pending | pending |
| Cleanup confined to new attempt root | true | pending | pending |
| Host write bits used as pass/fail | false | pending | pending |
| Historical mutation | false | pending | pending |

## 7. Runtime Durability

- Decision: `pending`
- Runtime: `ONNX Runtime v1.31.1`
- Runtime attempt: `rp-c2fe1c88f694fc1e`
- Dependency closure: `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`
- Durable location/protection evidence: `pending`
- Read-only mount policy: `pending`
- Fresh runtime included later: `pending`
- Residual risk: `pending`

## 8. State Machine Correction

- Pre-approval states defined: `pending`
- `preflight-failed-before-approval` legal: `pending`
- Historical state meanings unchanged: `pending`
- Transition tests: `pending`
- Attempt ID issued: `false`

## 9. Candidate-Neutral Parameterization

| Item | Prior issue | Correction | Status |
|---|---|---|---|
| Host paths | source constants | pending | pending |
| Commit SHA | source constant | pending | pending |
| Delivery hosts | source constants | pending | pending |
| Candidate identity | module binding | pending | pending |
| Runtime attempt | ambiguous carryover | pending | pending |
| Output location | source constant | pending | pending |

## 10. Workflow Governance Read-Back

- Existing procedure found: `pending`
- Live ruleset identity observed: `pending`
- Current index updated: `pending`
- Historical records rewritten: `false`
- Required checks weakened: `false`
- Residual: `pending`

## 11. Old Plan Disposition

```text
planDigest: 908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0
status: pending
reusable: pending
historicalRecordModified: false
```

## 12. Replacement Plan and Checkpoint

- Plan schema/version: `pending`
- Replacement plan digest: `pending`
- Digest reproducible: `pending`
- Material-change sensitivity: `pending`
- Route-evidence digest bound: `pending`
- Runtime decision bound: `pending`
- Historical-integrity policy bound: `pending`
- Machine-specific values excluded: `pending`
- Checkpoint digest: `pending`
- Checkpoint status: `pending`
- Operator approval: `not-issued`
- Attempt ID: `not-issued`
- Payload transfer authorized: `false`

## 13. Implementation Phases

| Phase | Spec task | Status | Evidence |
|---|---|---|---|
| Authority/retention | Task 1 | pending | pending |
| Route observation | Task 2 | pending | pending |
| Route/state correction | Task 3 | pending | pending |
| Historical integrity | Task 4 | pending | pending |
| Runtime/parameterization | Task 5 | pending | pending |
| Replacement plan/checkpoint | Task 6 | pending | pending |
| Verification | Task 7 | pending | pending |
| Architect handoff | Task 8 | pending | pending |

## 14. Deviations

| ID | Task | Condition | Authority impact | Scope impact | Decision | Approval | Resolution |
|---|---|---|---|---|---|---|---|
| none | pending | pending | pending | pending | pending | pending | pending |

## 15. Files Changed

| Path | Purpose | Allowed | Notes |
|---|---|---|---|
| pending | pending | pending | pending |

## 16. Verification Gate

| Command/check | Exit code | Result | Count/digest | Notes |
|---|---:|---|---|---|
| `uv sync --frozen` | pending | pending | pending | pending |
| Ruff format/lint | pending | pending | pending | pending |
| strict mypy | pending | pending | pending | pending |
| complete pytest | pending | pending | pending | pending |
| Track 12E review | pending | pending | pending | pending |
| Track 12F validators | pending | pending | pending | pending |
| all merged validators | pending | pending | pending | pending |
| route policy tests | pending | pending | pending | pending |
| historical integrity tests | pending | pending | pending | pending |
| replacement digest/checkpoint tests | pending | pending | pending | pending |
| corpus/baseline | pending | pending | pending | pending |
| fixture/comparison/calibration | pending | pending | pending | pending |
| workflow/dependency policy | pending | pending | pending | pending |
| docs/relative links | pending | pending | pending | pending |
| prohibited-artifact scan | pending | pending | pending | pending |
| `git diff --check` | pending | pending | pending | pending |
| working-tree inspection | pending | pending | pending | pending |

## 17. Scope and Mutation Proof

| Assertion | Required | Observed | Status |
|---|---|---|---|
| Payload body bytes accepted | 0 | pending | pending |
| Root/attempt created | false | pending | pending |
| Graph/session/Run | false | pending | pending |
| Dependency/lockfile change | false | pending | pending |
| Historical artifact changed | false | pending | pending |
| Operator approval issued | false | pending | pending |
| Candidate selected | false | pending | pending |
| Production authority introduced | false | pending | pending |

## 18. Independent Verification

- Verifier identity/class: `pending`
- Independent from implementation: `pending`
- Snapshot before/after: `pending`
- Checks: `pending`
- Findings: `pending`
- Result: `pending`

## 19. Principal Architect Review

- Review status: `pending`
- Verdict: `pending`
- Corrections: `pending`
- Canonical review digest: `pending`
- Evidence: `pending`

## 20. Final Authority State

```text
correctedPlanDisposition: pending
replacementPlanCreated: pending
replacementPlanDigest: pending
oldPlanStatus: pending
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

## 21. Proposed Outcome Commit and PR

- Proposed commit: `feat(evals): seal corrected SmolLM3 acquisition plan`
- Proposed PR title: `Seal corrected SmolLM3 acquisition plan`
- PR summary: `pending`
- Required checks: Quality, Tests, Repository Contracts, CodeQL Analyze, Dependency Review

## 22. Post-Merge Verification

- Merged PR: `pending`
- Merged SHA: `pending`
- Local main equals origin/main: `pending`
- Validation on merged SHA: `pending`
- CodeQL on merged SHA: `pending`
- Final state: `pending`
