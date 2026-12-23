# Track 12P-2 implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-22
- review authority: PatchPilot Principal Systems Architect
- session: `intelligence-track-12p2`
- verdict: `OPERATOR READINESS BLOCKED`
- disposition: `operator-readiness-blocked`
- readiness digest: `83c2cfda1b971ace788cd7c34e4319768618635f8d80759cf672a95bec3c583a`
- Gate A: `blocked`
- Gate B: `pending-future-executor-sha`
- Gate C: `awaiting-operator-action`
- Gate D: `passed`
- graph policy digest: `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d`
- `implementationAccepted`: true
- `liveExecutionAuthorized`: false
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

This acceptance applies to the readiness-gate implementation and its accurate blocked disposition. Live acquisition authority remains withheld.

The structured record is [track12p2-implementation-review.json](../../candidates/authorization/track12p2-implementation-review.json). Its `reviewDigest` is `f3e462190a25b91feb6c46fd7fab40e23b6b24e7df1b8936d432d90041714de8`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The sealed readiness field `reviewStatus` stays `pending-principal-architect-review` because that field is inside the readiness digest. This acceptance does not rewrite the readiness record. The execution record is [intelligence-track-12p2.md](../execution-records/intelligence-track-12p2.md). The specification is [intelligence-track-12p2.md](../specs/intelligence-track-12p2.md). The architecture note is [operator-acquisition-readiness.md](../architecture/operator-acquisition-readiness.md).

## Gate A: Independent operator signing

- development user: `rudzy123`
- development-user groups: `sudo`, `docker`, `lxd`
- Ed25519/OpenSSL verification contract preserved
- synthetic signature tests passed
- real private key not generated or accessed
- real signature not issued
- operator signer independence not demonstrated
- a separate Unix signing account alone is insufficient
- ordinary Unix filesystem permissions do not isolate the signer from an Agent with potential host-administration capabilities
- hardware-backed, independently operator-controlled signing is the preferred future direction, subject to compatibility and threat-model validation
- no real hardware signer selected or provisioned
- Gate A remains `blocked`

The sealed readiness record still proposes a dedicated signer account or a hardware token. That sealed proposal is not rewritten. The review finding is that a separate Unix account, by itself, does not establish operator independence while the development user retains `sudo`, `docker`, and `lxd` membership.

## Gate B: Exact merged SHA, checks, and ruleset

- merged Track 12P-1 SHA: `d8511e3ce9a1daffb5e8badb122693bb3f500a3c`
- ruleset ID: `26864084`
- ruleset name: `Require validation`
- enforcement: `active`
- bypass actors: none
- observed required contexts: `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review`, `CodeQL`
- Track 12P-1 PR head: `d307b4bb03e839fe1d8251267fbf668f7def1d96`
- six observed PR-head checks successful
- four observed merge-commit checks successful
- Dependency Review: not observed on merge push; pull-request-only
- CodeQL: not observed on merge push; unresolved
- a missing check is not classified as passed
- historical `rulesetApplicationStatus` remains `not-applied`
- no ruleset or required check was changed
- Gate B remains `pending-future-executor-sha`

PR-head checks and merge-commit push checks are distinct observations. Future acquisition requires fresh attestation of the actual subsequent acquisition Session's merged executor SHA. The historical Track 12P-1 SHA is not automatically that executor.

## Gate C: Durable external storage

- proposed path: `/srv/patchpilot-evals-artifacts`
- proposed path remains absent
- operator authorization: not issued
- no root created, chmodded, moved, or deleted
- filesystem: `ext4`
- device: `64513`
- implementation observed free bytes: `1255345926144`
- required floor: `7655573384`
- Gate C remains `awaiting-operator-action`

A later independent host read-back observed `1255324004352` free bytes. That later observation remains above the required floor and does not establish a durable root.

## Gate D: Closed graph operator policy

- graph policy: closed tuple
- domain: `com.microsoft`
- operator: `MatMulNBits`
- version: `1`
- provider: `CPUExecutionProvider`
- supported types: `float`, `MLFloat16`
- rejected type: `bfloat16`
- graph-policy digest: `57ed0e5b800e1e3d6d03fca96b2ffe7aa3a502a80c4b095481be9ac4bc6c9b8d`
- blanket `com.microsoft` authorization: false
- actual SmolLM3 graph observed: false
- actual graph compatibility: unverified
- historical Track 12N artifacts accessed: false
- Gate D: `passed` as a prospective policy, not as actual graph qualification

## Historical preservation

- Track 12N attempt `147d1a7f139c986e7b32f5b43bd68b6e3aa03b0ea088cee9b35a3f766f847942` remains consumed
- Track 12N inventory gate remains failed
- Track 12O canonicalization remains accepted
- Track 12P-0 synthetic executor remains accepted
- Track 12P-1 readiness remains accepted
- no historical record or preserved payload modified

## Frozen authority

```text
operatorReadinessDisposition: operator-readiness-blocked
liveExecutionAuthorized: false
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

Operational authority stays unchanged and withheld. Repository Contracts validates `operator-acquisition-readiness-validation` and `track12p2-implementation-review-validation` and does not call Run. The validator does not transfer a payload, open a preserved attempt, create an external root, generate a signing key, provision a hardware signer, load a graph, create a session, or issue operator approval. The procedure is [track12p2-operator-readiness.md](../operations/track12p2-operator-readiness.md).
