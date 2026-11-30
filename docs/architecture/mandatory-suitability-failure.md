# Mandatory suitability failure

Track 11 records whether the Track 10A systematic schema failure violates a committed mandatory criterion. The record is [mandatory-suitability-failure.json](../../candidates/authorization/mandatory-suitability-failure.json).

`citedCriterion` is `schema-compatibility`. `criterionApplicable` is true for `LiquidAI/LFM2.5-1.2B-Instruct` and the Finding Explanation Assistant (`authorizedUseCase` `finding-explanation-assistant`, `promptTemplateId` `finding-explanation-1.0.0`). `mandatoryCriterion` is false. `mandatoryFailure` is false. Applicability stays separate from mandatory status.

The Track 4 mandatory criteria are the `MANDATORY` tuple in [candidate_eligibility.py](../../src/patchpilot_intelligence_evals/candidate_eligibility.py) and `MANDATORY_CRITERIA` in [evidence_closure.py](../../src/patchpilot_intelligence_evals/evidence_closure.py). The list is also stated in [real-candidate-selection.md](real-candidate-selection.md). `schemaConformanceInMandatoryCriteria` is false.

[explanation-suitability-contract.md](explanation-suitability-contract.md) maps `schema-compatibility` to `outputSchemaValidity` with pass authority `empirical-harness`. The disqualifier is `official-prohibition-of-evidence-bounded-explanation`. `officialProhibition` is false.

[promotion-gates.md](promotion-gates.md) and [metrics.py](../../src/patchpilot_intelligence_evals/metrics.py) keep `outputSchemaValidity` at `exactly-100` with kind `proposed-percentage`. This diagnostic leaves `percentageMetrics` false, `promotionGateAttempt` false, and `percentageStatus` `unmeasured`. `soleBasisUncalibratedPercentageGate` is false.

[systematic-schema-failure.md](systematic-schema-failure.md) records that a met threshold does not reject or select the candidate. `metThresholdRejectsCandidate` is false. `metThresholdSelectsCandidate` is false. [intelligence-track-10.md](../specs/intelligence-track-10.md) permits rejection for an existing mandatory-criterion failure or a committed future diagnostic decision rule. The sealed conclusion uses the committed rule in the systematic-schema-failure record.

The cited Track 10A observation is plan `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75`, review `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`, summary `65e5644e9b335f01aca61a1b0eed520f59e7c97a0a5bd3c3a2db68d65c614063`, closeout `0dc4601b10200f6f586918f7dcecaee00b0dbbc4aac86136176b445fdc7df74f`, and readiness `effb48a9b5ecba238b45ef2cbacfc54ca0bde74fcf8211d55424e855687c7742`. Six runs, six `candidate-output` failures, six categories, zero schema-valid responses, zero unresolved responses, and zero infrastructure failures. `thresholdPrecommitted` is true. `thresholdMet` is true. `diagnosticConclusion` is `systematic-schema-failure-established`. `responseShapeConsistency` is `divergent`. Observed `realModelExecuted` is true. `authorizesRejection` is false. `automaticCandidateRejection` is false. `candidateDisposition` is `candidate-rejection-withheld`.

The historical Track 7 disqualifier `local-resource-fit` stays `historicalDisqualifierIsThisFailure` false. The memory conclusion `within-ceiling-with-limited-headroom` stays positive evidence. `memoryEvidenceDiscardsSchemaFinding` is false.

`weightedScore` stays null. `qualifyingCandidate` stays false. `qualifyingCandidateCount` stays 0. `selectionOutcome` stays `no-selection`. `furtherExecutionAuthorized` stays false. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false.

`replacementPlanDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`. `containsExecutionInstructions` stays false. `deletionPerformed` stays false. `currentExecutionAuthority` stays false. `executionStatus` stays `not-executed`.
