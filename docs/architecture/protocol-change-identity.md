# Protocol change identity

Protocol changes for future candidates are classified by [protocol-change-classification.json](../../candidates/authorization/protocol-change-classification.json). The closed schema is [protocol-change-classification.schema.json](../../schemas/protocol-change-classification.schema.json). The governing specification is [intelligence-track-11a.md](../specs/intelligence-track-11a.md). The committed criterion catalog remains [real-candidate-selection.md](real-candidate-selection.md).

`sessionId` is `intelligence-track-11a`. `governanceVersion` is `response-contract-governance-1.0.0`. `governanceDisposition` is `response-contract-compatibility-adopted-as-mandatory`. `applicability` and `effectiveBoundary` are `prospective-after-track-11a-merge`. `effectiveRepositoryState` is `not-merged`. `schemaVersion` is `1.0.0`. `authorizedUseCase` is `finding-explanation-assistant`.

`editorialKind` is `editorial-clarification`. `editorialPreservesProtocolIdentity` stays true. An editorial clarification keeps the existing protocol identity, so results of that clarification stay inside one identity.

A material change creates a new evaluation protocol identity. `materialChangeCreatesNewProtocolIdentity` stays true. The material kinds are `material-prompt`, `response-schema`, `publisher-template`, `adapter-behavior`, `decoding`, `runtime`, `artifact`, `intended-use`, and `execution-boundary`.

Results from different protocol identities stay separate. `resultsCombinedAcrossIdentities` stays false. `mixedProtocolIdentitiesCombinable` stays false. `mixedGovernanceVersionsProhibited` stays true. `protocolIdentityRequired` stays true. Protocol identity cannot drift to rescue a candidate.

Reevaluation of a failed future candidate requires a new Session after a material change. `reconsiderationRequiresNewSession` stays true. `promptOnlyRetryPermitted` stays false. Prompt-only retry of the same immutable candidate is prohibited. The material examples that can support that reconsideration are `new-official-model-revision`, `new-official-onnx-revision`, `officially-changed-publisher-template`, `officially-documented-structured-output-capability`, `candidate-specific-adapter-correction-without-semantic-authority-change`, and `product-approved-protocol-change-independent-of-candidate-failure`.

`blockedOutcomes` are `screen-blocked-by-infrastructure` and `screen-blocked-by-security`. `unresolvedOutcomes` are `screen-incomplete` and `screen-unresolved`. `failureAuthorities` are `candidate-output`, `adapter`, `protocol`, `evaluator`, `measurement-infrastructure`, `security-boundary`, and `unresolved`. Official evidence stays distinct from empirical evidence. `officialEvidenceEstablishesObservedSchemaCompatibility` stays false. `onlyCandidateOutputEstablishesMandatoryFailure` stays true. `oneFailureDisqualifying` stays true. `candidateFailureDistinctFromInfrastructureFailure` stays true. `passThreshold` is `six-of-six`. `screenRunCount` is 6.

`planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`. `containsExecutionInstructions` stays false. `currentExecutionAuthority` stays false. `furtherExecutionAuthorized` stays false. `installationAuthorized` stays false. `cleanupAuthorizationStatus` stays `not-authorized`.

`candidateDisposition` stays `candidate-rejection-withheld`. `candidateRejected` stays false. `track11RecordChanged` stays false. `retroactiveApplicationProhibited` stays true. `retroactiveRejectionPermitted` stays false. `selectionOutcome` stays `no-selection`. `weightedScore` stays null. `qualifyingCandidate` stays false. `qualifyingCandidateCount` stays 0. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false.

The classification is candidate-neutral. The record identity digest is the SHA-256 of the canonical JSON with `identityDigest` removed.
