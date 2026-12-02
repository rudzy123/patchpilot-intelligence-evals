# Future candidate roadmap

The roadmap record is [future-candidate-roadmap.json](../../candidates/authorization/future-candidate-roadmap.json). Its schema is [future-candidate-roadmap.schema.json](../../schemas/future-candidate-roadmap.schema.json).

`roadmapOutcome` is `future-candidate-discovery-justified`. `candidateDisposition` is `candidate-rejection-withheld`. Those fields are separate. `sessionId` is `intelligence-track-11`. `schemaVersion` is `1.0.0`.

The next session is a new Candidate Discovery Session in principle. `nextSession` stays `new-candidate-discovery-session`. `authorizesFutureDiscoveryInPrinciple` stays true. This record keeps `discoveryPlanDigest` at `not-issued`, `operatorApproval` at `not-issued`, and `resultRootState` at `not-created`. `namedSuccessorCandidate` stays false. `authorizesAutomaticReopening` stays false.

The historical candidate remains `LiquidAI/LFM2.5-1.2B-Instruct`, source revision `b9d816ab510f9a28dca37cb182e9da8b0226e13c`, ONNX revision `10f72e70abf67ac0fd7ebf15bc5854726891d864`, precision `FP32`, and runtime `v1.31.1`.

The Track 10A plan digest `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75` is consumed and non-reusable. `track10aPlanConsumed` stays true. `track10aPlanReusable` stays false. `replacementPlanDigest` stays `not-issued`. The Track 10A review digest is `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`.

Discovery in principle keeps these boundaries:

1. The next session is a new Candidate Discovery Session only.
2. This immutable candidate stays closed to automatic reopening.
3. Current mandatory provenance, license, tokenizer, artifact, storage, hardware, runtime, and suitability criteria apply. The committed criterion catalog remains [real-candidate-selection.md](real-candidate-selection.md).
4. Where a publisher states schema compatibility, that statement is explicit pre-acquisition evidence. Pass authority stays `empirical-harness`, as recorded in [explanation-suitability-contract.md](explanation-suitability-contract.md).
5. Controlled acquisition follows a later Principal Architect review. `authorizesAcquisition` stays false.
6. Validated evaluation infrastructure may be reused.
7. Production integration follows a completed evaluation and a later disposition review. `authorizesProductionIntegration` stays false.

`selectionOutcome` stays `no-selection`. `weightedScore` stays null. `qualifyingCandidate` stays false. `qualifyingCandidateCount` stays `0`. `furtherExecutionAuthorized` stays false. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. `currentExecutionAuthority` stays false.

Shadow mode, PatchPilot integration, release, and deployment stay unauthorized. `containsExecutionInstructions` stays false.

The schema vocabulary also contains `evaluation-program-paused`, `evaluation-program-closed-no-selection`, and `blocked-by-unresolved-authority`. The committed outcome remains `future-candidate-discovery-justified`. The validator reports `unsupported-roadmap` for those three when discovery stays unauthorized, and `contradictory-authority` when discovery in principle is combined with program closure, a discovery plan digest, a named successor, automatic reopening, production integration, another selection outcome, or a missing boundary.

This roadmap leaves the Track 10 proportionality record in [candidate-investment-proportionality.md](candidate-investment-proportionality.md) unchanged. Established systematic schema failure in [systematic-schema-failure.md](systematic-schema-failure.md) remains the Track 10A evidence. The Track 11 decision procedure is [intelligence-track-11.md](../specs/intelligence-track-11.md). The validator reads committed records and does not execute a model.

Track 11A records prospective response-contract governance. The Track 11 roadmap JSON [future-candidate-roadmap.json](../../candidates/authorization/future-candidate-roadmap.json) stays unchanged. A later discovery session cites governance version `response-contract-governance-1.0.0`. `discoveryBegun` stays false, and that prerequisite record names no successor. The prerequisite is [future-candidate-eligibility.md](../governance/future-candidate-eligibility.md). Historical applicability is [historical-non-retroactivity.md](../governance/historical-non-retroactivity.md). Protocol identity is [protocol-change-identity.md](protocol-change-identity.md). The clarification is [track11a-governance-clarification.md](../provenance/track11a-governance-clarification.md).
