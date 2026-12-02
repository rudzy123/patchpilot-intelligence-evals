# Mandatory response-contract compatibility

The criterion record is [response-contract-governance.json](../../candidates/authorization/response-contract-governance.json). Its schema is [response-contract-governance.schema.json](../../schemas/response-contract-governance.schema.json). The specification is [intelligence-track-11a.md](../specs/intelligence-track-11a.md).

`governanceDisposition` is `response-contract-compatibility-adopted-as-mandatory`. `governanceVersion` is `response-contract-governance-1.0.0`. `sessionId` is `intelligence-track-11a`. `schemaVersion` is `1.0.0`. `authorizedUseCase` is `finding-explanation-assistant`. `candidateNeutral` is true. `mandatoryForFutureCandidates` is true.

The criterion text is:

> A future Finding Explanation Assistant candidate must reliably produce the exact authorized, bounded, schema-compatible response contract under the approved prompt, publisher template, adapter, runtime, artifact, isolation, and resource boundary. A candidate-attributed failure to produce that contract during the mandatory empirical screen is a mandatory suitability failure.

`machineContractDistinctFromSemanticQuality` is true. `semanticQualityIsNotMachineContract` is true. `officialEvidenceDistinctFromEmpiricalEvidence` is true. `officialEvidenceEstablishesObservedSchemaCompatibility` is false. `onlyCandidateOutputEstablishesMandatoryFailure` is true. `candidateFailureDistinctFromInfrastructureFailure` is true. `oneFailureDisqualifying` is true. `passThreshold` is `six-of-six`. `screenRunCount` is 6.

Applicability is prospective. `applicability` and `effectiveBoundary` are `prospective-after-track-11a-merge`. `effectiveRepositoryState` is `not-merged`. `appliesBeforeAcquisition` is true. `appliesAfterExecution` is true. `historicalExclusion` is `work-begun-before-track-11a-merge`.

Before an empirical-screen pass, the candidate stays excluded from ranking, nonqualifying, and unselected. `beforePassExcludedFromRanking` is true. `beforePassQualifying` is false. `beforePassSelectable` is false. `weightedScore` is null before that pass and stays null after a candidate-attributed mandatory failure. `afterMandatoryFailureExcludedFromRanking` is true.

Selection stays `no-selection` unless another candidate qualifies. `selectionRemainsNoSelectionUnlessAnotherCandidateQualifies` is true. `selectionOutcome` is `no-selection`. `qualifyingCandidate` is false. `qualifyingCandidateCount` is 0. `furtherExecutionUnauthorizedExceptReconsideration` is true. `furtherExecutionAuthorized` is false.

Track 11 records are not rewritten. `track11RecordChanged` is false. `retroactiveApplicationProhibited` is true. `retroactiveRejectionPermitted` is false. `supersededAuthority` is `track-11-schema-conformance-nonmandatory-for-this-candidate`. `candidateDisposition` stays `candidate-rejection-withheld`. `candidateRejected` stays false. The Track 11 acceptance record is [track11-implementation-review.md](../provenance/track11-implementation-review.md).

`failureAuthorities` are `candidate-output`, `adapter`, `protocol`, `evaluator`, `measurement-infrastructure`, `security-boundary`, and `unresolved`. `blockedOutcomes` are `screen-blocked-by-infrastructure` and `screen-blocked-by-security`. `unresolvedOutcomes` are `screen-incomplete` and `screen-unresolved`. `protocolIdentityRequired` is true. `mixedProtocolIdentitiesCombinable` is false. `mixedGovernanceVersionsProhibited` is true.

`planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`. `containsExecutionInstructions` stays false. `currentExecutionAuthority` stays false. `installationAuthorized` stays false. `productionReady` stays false. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `cleanupAuthorizationStatus` stays `not-authorized`.

The committed criterion catalog remains [real-candidate-selection.md](real-candidate-selection.md). The suitability contract remains [explanation-suitability-contract.md](explanation-suitability-contract.md). Promotion gates remain [promotion-gates.md](promotion-gates.md). The future-candidate roadmap remains [future-candidate-roadmap.md](future-candidate-roadmap.md).

The identity digest is the SHA-256 of the canonical JSON with `identityDigest` removed.
