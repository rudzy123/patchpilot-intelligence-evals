# Candidate rejection authority

Track 11 reviews the sealed Track 10A systematic schema failure for `LiquidAI/LFM2.5-1.2B-Instruct` and withholds rejection. The disposition record is [candidate-rejection-disposition.json](../../candidates/authorization/candidate-rejection-disposition.json). The closed schema is [candidate-rejection-disposition.schema.json](../../schemas/candidate-rejection-disposition.schema.json).

`candidateDisposition` is `candidate-rejection-withheld`. `rejectionReason` is the closed token `not-applicable`. `mandatoryCriterion` stays false. `mandatoryFailureSupported` stays false. `criterionApplicable` stays true because `schema-compatibility` applies to this candidate and the Finding Explanation Assistant. Applicability stays separate from mandatory status.

The Track 10A evidence remains: plan `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75` with `planDisposition` `consumed` and `planReusable` false, six completed runs, six qualifying candidate-output schema failures, six affected categories, zero schema-valid responses, zero unresolved responses, and zero infrastructure failures. The threshold was precommitted and met. `authorityConflict` stays false. `responseShapeConsistency` stays `divergent`. `diagnosticConclusion` stays `systematic-schema-failure-established`. The review digest is `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`. The summary digest is `65e5644e9b335f01aca61a1b0eed520f59e7c97a0a5bd3c3a2db68d65c614063`. The closeout digest is `0dc4601b10200f6f586918f7dcecaee00b0dbbc4aac86136176b445fdc7df74f`. The external readiness digest is `effb48a9b5ecba238b45ef2cbacfc54ca0bde74fcf8211d55424e855687c7742`.

That evidence makes this disposition review eligible. The committed mandatory criteria in [real-candidate-selection.md](real-candidate-selection.md) remain explicit weight-use license, commercial-use position, redistribution position, immutable official revision, no remote-code requirement, fully offline runtime support, tokenizer provenance, artifact digest capability, local resource fit, bounded subprocess compatibility, no mandatory telemetry, no tenant-data requirement, official model card, documented limitations, and no PatchPilot production dependency. Response-schema conformance is outside that list. [explanation-suitability-contract.md](explanation-suitability-contract.md) maps `schema-compatibility` to `outputSchemaValidity` with pass authority `empirical-harness`. [promotion-gates.md](promotion-gates.md) keeps 100% output-schema validity as an uncalibrated proposed percentage gate. This diagnostic leaves `percentageMetrics` and `promotionGateAttempt` false. `soleBasisUncalibratedPercentageGate` stays false. [systematic-schema-failure.md](systematic-schema-failure.md) records that a met threshold withholds rejection and selection. The schema-invariant record [schema-invariant-review.json](../../candidates/authorization/schema-invariant-review.json) keeps `mandatoryCriteriaIncludeSchemaConformance` false.

The candidate identity stays source revision `b9d816ab510f9a28dca37cb182e9da8b0226e13c`, ONNX revision `10f72e70abf67ac0fd7ebf15bc5854726891d864`, precision `FP32`, runtime `v1.31.1`, candidate attempt `cd-20b7ceee37a62cba`, and runtime attempt `rp-c2fe1c88f694fc1e`. `sessionId` stays `intelligence-track-11`.

Frozen on this record:

- `weightedScore` stays null.
- `qualifyingCandidate` stays false.
- `qualifyingCandidateCount` stays 0.
- `selectionOutcome` stays `no-selection`.
- `furtherExecutionAuthorized` stays false.
- `calibrationStatus` stays `not-approved`.
- `comparisonWinner` stays null.
- `productionReady` stays false.
- `installationAuthorized` stays false.
- `automaticCandidateRejection` stays false.
- `authorizesRejection` stays false.
- `currentExecutionAuthority` stays false.

Rejection, if a later record authorized it, would remove this candidate only from the current Finding Explanation Assistant program. `rejectionWouldMeanProgramRemovalOnly` stays true. `rejectionClaimMade` stays false, so this record does not make that rejection claim. `rejectionScope` stays `current-finding-explanation-assistant-program`.

Positive evidence and negative evidence both stay retained. The committed Track 10A plan file stays `not-executed`. This record issues no plan digest, operator approval, or result root. `replacementPlanDigest` and `futurePlanDigest` stay `not-issued`. Historical consumed digests stay non-reusable: `8280ec639abd60edad7d49c1129d691822c17be06d7ef15aa2fcb5425bdbf0a2`, `572fc9da2bf5c3d378a56764672617849d317df293fdbc29d85b40e70ae27d2b`, `2133054bea8db11822cc65f6ea9c45f1ba1500f1aef67d314fbccca764155350`, and `6c4a9e6c64a3afe3c1cbb36d19985880beb067fdb9b5634752e8c4d1482560f1`.

The schema accepts every Track 11 disposition token. The sealed token is `candidate-rejection-withheld`. The validator recognizes an in-memory `candidate-rejected` body only when the full mandatory conjunction holds, and it does not write that body.
