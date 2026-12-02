# Future candidate eligibility

The future-discovery prerequisite record is [future-discovery-prerequisites.json](../../candidates/authorization/future-discovery-prerequisites.json). Its schema is [future-discovery-prerequisites.schema.json](../../schemas/future-discovery-prerequisites.schema.json).

`sessionId` is `intelligence-track-11a`. `schemaVersion` is `1.0.0`. `governanceVersion` and `requiredGovernanceVersion` are `response-contract-governance-1.0.0`. `governanceDisposition` is `response-contract-compatibility-adopted-as-mandatory`. `applicability` and `effectiveBoundary` are `prospective-after-track-11a-merge`. `effectiveRepositoryState` is `not-merged`. `authorizedUseCase` is `finding-explanation-assistant`.

`futureDiscoveryReadiness` is `ready-for-a-later-discovery-session`. `discoveryBegun` stays false. `thisSessionAuthorizesDiscovery` stays false. `namedSuccessorCandidate` stays false. This session names no candidate.

A later discovery session must cite the governance version `response-contract-governance-1.0.0` and the evidence contracts in `requiredSchemaIds`:

- `urn:patchpilot-intelligence-evals:schema:response-contract-governance:v1`
- `urn:patchpilot-intelligence-evals:schema:pre-acquisition-structured-output-evidence:v1`
- `urn:patchpilot-intelligence-evals:schema:mandatory-schema-screen:v1`
- `urn:patchpilot-intelligence-evals:schema:protocol-change-classification:v1`
- `urn:patchpilot-intelligence-evals:schema:historical-governance-applicability:v1`
- `urn:patchpilot-intelligence-evals:schema:future-discovery-prerequisites:v1`

`preAcquisitionClassificationRequired` stays true. The required readiness flags are `governanceRecordsValidate`, `criterionReferencedByEligibility`, `criterionReferencedByScreening`, `criterionReferencedByScoring`, `criterionReferencedBySelection`, `discoveryTemplateIncludesPreAcquisitionClassification`, `empiricalScreenSchemasExist`, `historicalNonRetroactivityExplicit`, `repositoryContractsEnforce`, `ciArtifactFree`, and `ciInferenceFree`. Every required flag true returns `ready-for-a-later-discovery-session`. A missing or false flag returns `not-ready`. Discovery authorization stays false. The sealed record does not begin discovery.

`planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`. `containsExecutionInstructions` stays false. `track11RecordChanged` stays false.

`candidateDisposition` stays `candidate-rejection-withheld`. `candidateRejected` stays false. `qualifyingCandidate` stays false. `qualifyingCandidateCount` stays 0. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `furtherExecutionAuthorized` stays false. `currentExecutionAuthority` stays false. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. `cleanupAuthorizationStatus` stays `not-authorized`.

`passThreshold` is `six-of-six`. `screenRunCount` is 6. `oneFailureDisqualifying` stays true. `onlyCandidateOutputEstablishesMandatoryFailure` stays true. `candidateFailureDistinctFromInfrastructureFailure` stays true. `protocolIdentityRequired` stays true. `mixedProtocolIdentitiesCombinable` stays false. `mixedGovernanceVersionsProhibited` stays true. `retroactiveApplicationProhibited` stays true. `retroactiveRejectionPermitted` stays false. `officialEvidenceDistinctFromEmpiricalEvidence` stays true. `officialEvidenceEstablishesObservedSchemaCompatibility` stays false.

Blocked screen outcomes are `screen-blocked-by-infrastructure` and `screen-blocked-by-security`. Unresolved screen outcomes are `screen-incomplete` and `screen-unresolved`. Failure authorities are `candidate-output`, `adapter`, `protocol`, `evaluator`, `measurement-infrastructure`, `security-boundary`, and `unresolved`.

The discovery-in-principle roadmap remains [future-candidate-roadmap.md](../architecture/future-candidate-roadmap.md). Selection remains [real-candidate-selection.md](../architecture/real-candidate-selection.md). The Track 11A specification is [intelligence-track-11a.md](../specs/intelligence-track-11a.md).
