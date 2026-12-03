# Track 12 candidate discovery

Session `intelligence-track-12` records a governed discovery pass on 2026-12-02. It inspects official metadata only. It does not download weights, clone a repository, install a runtime, convert a checkpoint, or execute a model.

The Track 11A future-discovery record is unchanged. `discoveryBegun` stays false there. `namedSuccessorCandidate` stays false there. This session's landscape is a new record, and `researchBegun` is true only on that record.

## Outcome

Verdict: `ONE FINALIST RECOMMENDED FOR ACQUISITION REVIEW`.

The finalist is the q4 ONNX identity of `HuggingFaceTB/SmolLM3-3B-ONNX` at revision `583cadea149c60c0a737786f61ace5775e165d99`. The fp16 identity of the same revision is shortlisted and is not equivalent. The fp32 identity of the same revision stays over the artifact ceiling.

`selectionOutcome` stays `no-selection`. `weightedScore` stays null. `qualifyingCandidate` stays false. `qualifyingCandidateCount` stays 0. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `installationAuthorized` stays false. `furtherExecutionAuthorized` stays false. `currentExecutionAuthority` stays false. `candidateDisposition` stays `candidate-rejection-withheld`. `effectiveRepositoryState` stays `not-merged`. `planDigest` stays `not-issued`.

## Records

- [source-register.json](../../candidates/discovery/source-register.json)
- [landscape.json](../../candidates/discovery/landscape.json)
- [structured-output-evidence.json](../../candidates/discovery/structured-output-evidence.json)
- [resource-estimates.json](../../candidates/discovery/resource-estimates.json)
- [exclusions.json](../../candidates/discovery/exclusions.json)
- [shortlist.json](../../candidates/discovery/shortlist.json)
- [finalist-recommendation.json](../../candidates/discovery/finalist-recommendation.json)
- [acquisition-review-prerequisites.json](../../candidates/authorization/acquisition-review-prerequisites.json)

The method is [governed-candidate-discovery.md](../architecture/governed-candidate-discovery.md). The recommendation note is [track12-finalist-recommendation.md](../discovery/track12-finalist-recommendation.md).

## Acceptance

On 2026-12-03 the Principal Systems Architect accepted this discovery result. The verdict is `ONE FINALIST RECOMMENDED FOR ACQUISITION REVIEW`. The acceptance record is [track12-implementation-review.md](track12-implementation-review.md). That acceptance does not change the Track 11A future-discovery record. `discoveryBegun` stays false there. `acquisitionAuthorized` stays false.
