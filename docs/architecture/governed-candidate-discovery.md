# Governed candidate discovery

Track 12 is a discovery session under `response-contract-governance-1.0.0`. It records official evidence for exact candidate-artifact identities. It does not acquire, convert, load, or execute a model.

The Track 11A future-discovery record stays sealed. `discoveryBegun` stays false on that record, and its session id stays `intelligence-track-11a`. Track 12 uses session id `intelligence-track-12`. Research is recorded only by `researchBegun` on the Track 12 landscape.

## Bounds

The landscape holds at most eight fully analyzed identities. The shortlist holds at most three. The recommendation names at most one finalist. Serious exclusions are recorded separately and are not used to fill the landscape.

A normalized identity is `publisher / repository / immutable revision / precision / artifact format`. Source weights, an ONNX graph, a quantized file, and a community conversion are different identities.

## Scoring

Discovery ranking uses the category weights in the candidate eligibility record: license and provenance 25, security and offline use 20, hardware fit 20, evaluation suitability 20, model card 10, and runtime maturity 5. The integer is `discoveryScore`.

`weightedScore` stays null. `empiricalScreenPassed` stays false. `qualifyingCandidate` stays false. A discovery score is computed only after every discovery-stage mandatory criterion passes. A mandatory failure stays unscored. A score cannot override a license, provenance, remote-code, hosted-only, resource, or response-contract block.

The tie-break prefers a clearer license, no remote code, lower estimated peak memory, a smaller artifact, a stronger immutable identity, model-card disclosure, and runtime maturity, in that order. Popularity and leaderboards are not inputs.

## What a recommendation authorizes

A finalist recommendation authorizes only a later Principal Architect acquisition review. `acquisitionAuthorized` stays false. `planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `resultRootState` stays `not-created`. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false.

The historical candidate `LiquidAI/LFM2.5-1.2B-Instruct` stays closed, unselected, and outside this ranking. A newer revision of that same repository is not ranked.

The landscape record is [landscape.json](../../candidates/discovery/landscape.json). The shortlist is [shortlist.json](../../candidates/discovery/shortlist.json). The recommendation is [finalist-recommendation.json](../../candidates/discovery/finalist-recommendation.json).
