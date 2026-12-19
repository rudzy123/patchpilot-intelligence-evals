# Track 12P-0 implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-19
- review authority: PatchPilot Principal Systems Architect
- session: `intelligence-track-12p0`
- verdict: `ACQUISITION EXECUTOR REHEARSED AND HARDENED`
- disposition: `acquisition-executor-rehearsed-and-hardened`
- executor contract digest: `8d3c18c6a448eeac2fe21b35a665640482d78e40784806bb0a864ac42fd735f8`
- `syntheticEndToEndPassed`: true
- graph policy digest: `0d6a4bdd092ac8f283fc9d897647e62757668673791a59cc46dc5f9eaf3dccf8`
- `graphPolicyResolved`: false
- `liveExecutionAuthorized`: false
- `independentOperatorApprovalReady`: false
- `durableExternalRootVerified`: false
- `requiredGitHubChecksReadBack`: false
- `newAcquisitionPlanCreated`: false
- `newAttemptIssued`: false
- `operatorApproval`: `not-issued`
- `payloadTransferAuthorized`: false
- `acquisitionAuthorized`: false
- `providerBindingDynamicallyVerified`: false
- `candidateExecuted`: false
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

This acceptance applies to the synthetic executor and failure-journaling implementation only. Live acquisition authority remains withheld.

The structured record is [track12p0-implementation-review.json](../../candidates/authorization/track12p0-implementation-review.json). Its `reviewDigest` is `73262ddc5c701295c7f90dc252d707caf1d70fddfff2ad768bb0ea75f008b2f1`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The sealed contract field `reviewStatus` stays `pending-principal-architect-review` because that field is inside the contract digest. This acceptance does not rewrite the contract. The execution record is [intelligence-track-12p0.md](../execution-records/intelligence-track-12p0.md). The specification is [intelligence-track-12p0.md](../specs/intelligence-track-12p0.md). The architecture note is [acquisition-executor-rehearsal.md](../architecture/acquisition-executor-rehearsal.md).

## Shared executor architecture

- Future live entrypoint: `execute_acquisition`
- Inputs are candidate-neutral validated records: sealed plan, machine checkpoint, approval evidence, candidate descriptor, code-identity probe, and injected transport, clock, graph inspector, and load-proof launcher
- The new executable path has no attempt-specific or host-specific constants
- Inventory verification stays the shared Track 12O verifier `verify_transferred_inventory`
- Historical Track 12L and Track 12N executors remain for sealed replay
- Historical attempt reuse is rejected
- CPU-only and mechanical no-Run restrictions remain in force
- Live mode is blocked in this Session

## Synthetic rehearsal

The positive path traversed the same `execute_acquisition` entrypoint:

approval validation → attempt consumption → synthetic transfer → inventory verification → synthetic extraction → graph inspection interface → fake CPU-only no-Run load proof → sealing → atomic no-replace promotion → re-verification.

Observed success: disposition `candidate-and-runtime-verified-and-promoted`, state `promoted`, `runInvoked` false, `candidateExecuted` false, one fake launcher call, both verified seals present, and the quarantine path absent after promotion. The real runtime and the real candidate were not exercised.

`tests/test_acquisition_executor_rehearsal.py` passed 22 tests. Negative tests recorded:

| Scenario | Observed | Status |
|---|---|---|
| Preflight failure | `preflight-injected` | passed |
| Transfer failure | `transfer-injected` | passed |
| Inventory mismatch | `inventory-injected` | passed |
| Graph-inspection failure | `graph-injected` | passed |
| Load-proof failure | `load-injected` | passed |
| Seal failure | `seal-injected` | passed |
| Promotion failure | `promotion-injected` | passed |
| Unknown exception | `unclassified-error` | passed |
| Partial journal | `partial-journal` | passed |
| Journal-write failure | `evidence-incomplete` | passed |
| Approval tampering | `approval` | passed |
| Stale checkpoint | `stale-checkpoint` | passed |
| Dirty or unverified executor SHA | `dirty-executor` and `unverified-ci` | passed |
| GPU provider | `provider-unresolved` | passed |
| Run invocation | `load-proof` | passed |
| Consumed historical attempt reuse | `attempt-reuse` | passed |

## Journaling contract

- append-only JSONL, version `acquisition-attempt-journal-1.0.0`
- each transition is written and fsynced
- the parent directory is fsynced
- attempt consumption is recorded before transfer or other effects
- an unexpected `Exception` after consumption becomes `unclassified-error`
- the exception type is recorded without the sensitive payload
- `BaseException` is not swallowed
- a journal-write failure becomes `evidence-incomplete`
- recovery cannot resume or promote

## Graph-policy limitations

Proposed tuple: `("com.microsoft", "MatMulNBits", 1)`

Graph-policy digest: `0d6a4bdd092ac8f283fc9d897647e62757668673791a59cc46dc5f9eaf3dccf8`

- first-party ONNX Runtime v1.31.1 operator evidence exists
- CPU kernel support was identified
- actual SmolLM3 graph operators remain unobserved
- `graphPolicyResolved` remains false
- live allowlist adoption is withheld
- blanket `com.microsoft` authorization is prohibited

## Future operational prerequisites

Before a live acquisition, all of the following remain unmet:

- exact merged green-CI executor commit SHA
- independently verified required GitHub checks
- operator read-back of the active GitHub ruleset
- operator-only approval mechanism
- durable non-age-managed external root
- fresh plan and machine checkpoint
- fresh single-use attempt
- exact runtime and candidate source revalidation
- graph-policy authorization

None of those prerequisites is marked complete.

## Historical preservation

- Track 12N attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` remains consumed
- Track 12N inventory gate remains failed
- Track 12O contract remains unchanged
- no preserved external payload was accessed or modified
- no historical record was rewritten
- no runtime or candidate payload was transferred

## Frozen authority

```text
syntheticEndToEndPassed: true
graphPolicyResolved: false
liveExecutionAuthorized: false
independentOperatorApprovalReady: false
durableExternalRootVerified: false
requiredGitHubChecksReadBack: false
newAcquisitionPlanCreated: false
newAttemptIssued: false
operatorApproval: not-issued
payloadTransferAuthorized: false
acquisitionAuthorized: false
providerBindingDynamicallyVerified: false
candidateExecuted: false
empiricalScreenPassed: false
weightedScore: null
selectionOutcome: no-selection
calibrationStatus: not-approved
comparisonWinner: null
productionReady: false
```

Operational authority stays unchanged and withheld. Repository Contracts validates `acquisition-executor-rehearsal-validation` and does not call Run. The validator does not transfer a payload, open a preserved attempt, create an external root, load a graph, create a session, or issue operator approval. The procedure is [track12p0-acquisition-rehearsal.md](../operations/track12p0-acquisition-rehearsal.md).
