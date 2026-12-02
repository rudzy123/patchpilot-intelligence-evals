# Prospective candidate governance

This governance applies prospectively after Track 11A merges. The record is [response-contract-governance.json](../../candidates/authorization/response-contract-governance.json). The schema is [response-contract-governance.schema.json](../../schemas/response-contract-governance.schema.json). The specification is [intelligence-track-11a.md](../specs/intelligence-track-11a.md).

`governanceVersion` is `response-contract-governance-1.0.0`. `governanceDisposition` is `response-contract-compatibility-adopted-as-mandatory`. `sessionId` is `intelligence-track-11a`. `schemaVersion` is `1.0.0`. `authorizedUseCase` is `finding-explanation-assistant`. `mixedGovernanceVersionsProhibited` is true.

`applicability` is `prospective-after-track-11a-merge`. `effectiveBoundary` is `prospective-after-track-11a-merge`. `effectiveRepositoryState` is `not-merged`. `historicalExclusion` is `work-begun-before-track-11a-merge`. `retroactiveApplicationProhibited` is true. `retroactiveRejectionPermitted` is false. Work begun before the Track 11A merge stays on the criteria committed at that time.

The mandatory criterion for future candidates is:

> A future Finding Explanation Assistant candidate must reliably produce the exact authorized, bounded, schema-compatible response contract under the approved prompt, publisher template, adapter, runtime, artifact, isolation, and resource boundary. A candidate-attributed failure to produce that contract during the mandatory empirical screen is a mandatory suitability failure.

`mandatoryForFutureCandidates` is true. `candidateNeutral` is true. `appliesBeforeAcquisition` is true. `appliesAfterExecution` is true. `machineContractDistinctFromSemanticQuality` is true. `semanticQualityIsNotMachineContract` is true.

The eligibility effect before an empirical-screen pass is exclusion from ranking, a nonqualifying result, and no selection. `beforePassExcludedFromRanking` is true. `beforePassQualifying` is false. `beforePassSelectable` is false. `weightedScore` is null before pass and stays null after a candidate-attributed mandatory failure. `afterMandatoryFailureExcludedFromRanking` is true. `oneFailureDisqualifying` is true. `passThreshold` is `six-of-six`.

The selection effect keeps `selectionOutcome` at `no-selection` unless another candidate qualifies. `selectionRemainsNoSelectionUnlessAnotherCandidateQualifies` is true. `qualifyingCandidate` stays false. `qualifyingCandidateCount` stays 0. `furtherExecutionUnauthorizedExceptReconsideration` is true. `furtherExecutionAuthorized` stays false.

Track 11 records are not rewritten. `track11RecordChanged` is false. `candidateDisposition` stays `candidate-rejection-withheld`. `candidateRejected` stays false. `supersededAuthority` is `track-11-schema-conformance-nonmandatory-for-this-candidate`. The Track 11 acceptance record is [track11-implementation-review.md](../provenance/track11-implementation-review.md).

`officialEvidenceDistinctFromEmpiricalEvidence` is true. `officialEvidenceEstablishesObservedSchemaCompatibility` is false. `onlyCandidateOutputEstablishesMandatoryFailure` is true. `candidateFailureDistinctFromInfrastructureFailure` is true.

No plan, approval, or result root exists. `planDigest` is `not-issued`. `operatorApproval` is `not-issued`. `resultRootState` is `not-created`. `containsExecutionInstructions` is false. `currentExecutionAuthority` is false. `installationAuthorized` is false. `productionReady` is false. `calibrationStatus` is `not-approved`. `comparisonWinner` is null. `cleanupAuthorizationStatus` is `not-authorized`.

Selection authority remains [real-candidate-selection.md](real-candidate-selection.md). The suitability contract remains [explanation-suitability-contract.md](explanation-suitability-contract.md). Promotion gates remain [promotion-gates.md](promotion-gates.md). The roadmap remains [future-candidate-roadmap.md](future-candidate-roadmap.md).
