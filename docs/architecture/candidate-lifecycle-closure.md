# Candidate lifecycle closure

This evaluation episode is closed as reviewed. The sealed disposition is `candidate-rejection-withheld`. The rejection reason is `not-applicable`. Rejection-reconsideration is `not-applicable` because rejection was not sealed.

Further execution of these immutable revisions requires a future explicit Session. A prompt-only retry does not qualify. Another execution of this same immutable candidate requires one of these material changes:

- a new official model revision
- a new official ONNX revision
- a materially changed publisher template
- an officially documented structured-output capability
- a changed authorized use case
- a revised response contract approved for product reasons independent of this candidate

The closeout is [candidate-lifecycle-closeout.json](../../candidates/authorization/candidate-lifecycle-closeout.json). Its schema is [candidate-lifecycle-closeout.schema.json](../../schemas/candidate-lifecycle-closeout.schema.json). `identityDigest` is the SHA-256 of the canonical record with that field removed. The sealed digest is `5fbf18cbdef79d99535c7432a23880650e65c10ec89af24b71261b64a6ad096c`.

The record cites candidate `LiquidAI/LFM2.5-1.2B-Instruct`, source revision `b9d816ab510f9a28dca37cb182e9da8b0226e13c`, ONNX revision `10f72e70abf67ac0fd7ebf15bc5854726891d864`, candidate attempt `cd-20b7ceee37a62cba`, and runtime attempt `rp-c2fe1c88f694fc1e`. Precision is `FP32`. Runtime is `v1.31.1`.

This closeout does not create a plan, an operator approval, or a result root. The committed Track 10A plan file stays `executionStatus` `not-executed` and `realModelExecuted` false. Inside this record only, plan digest `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75` is `consumed` and non-reusable. `replacementPlanDigest` is `not-issued`. The committed approval stays `not-approved`. `resultRootClass` is `schema-diagnostic-result`. No result-root path is recorded.

## Positive evidence

These findings stay true on the closed episode:

- same-filesystem atomic promotion `passed`
- cold 4,096 peak `7284371456`
- warm 4,096 peak `8511131648`
- cold 8,192 peak `9816231936`
- warm 8,192 peak `12271669248`
- resident ceiling `12884901888`
- headroom `613232640`
- source memory label `within-ceiling`
- review label `within-ceiling-with-limited-headroom`
- one candidate process `mandatory`
- the verified candidate was loaded and generation was observed
- observed `realModelExecuted` is true
- external sealed files were not rewritten
- `externalSealedRealModelExecuted` is false

The memory review identity digest is `47d8dc74f738d043a3fa58c40f936e3c9148ba88c45bb9e2cf1b23c0172796f2`. The source memory conclusion identity digest is `400b520b6d6c404415143ba8f9dbac31a2788f5d2864622281d213d7b24f328b`. Those records are [memory-evidence-review.json](../../candidates/authorization/memory-evidence-review.json) and [track8b-r2-memory-conclusion.json](../../candidates/authorization/track8b-r2-memory-conclusion.json).

## Negative evidence

The Track 10A diagnostic sealed six qualifying `candidate-output` schema failures across six categories. Schema-valid responses are zero. The threshold is met. The conclusion is `systematic-schema-failure-established`. Response shapes are `divergent`. The six run identifiers, stdout digests, extracted digests, and the empty-stderr digest are sealed from [track10a-schema-diagnostic-evidence.md](../provenance/track10a-schema-diagnostic-evidence.md). Response bodies are omitted.

The Track 9A ground stdout digest `b28e9aa7f5db74d23040d9b3045b5fc927bc2289378bb6bf676e4568ec20b0b9` belongs to a different run and is omitted. The Track 10A `case-ground-001-r1` stdout digest is `41457e4ef55a16fb0d98d79ce817684a31cbec55e4ca214b734dfe8c0a7f65e7`. The extracted digest on that Track 10A run is recorded only as that run's extracted digest.

The external summary digest is `65e5644e9b335f01aca61a1b0eed520f59e7c97a0a5bd3c3a2db68d65c614063`. The external closeout digest is `0dc4601b10200f6f586918f7dcecaee00b0dbbc4aac86136176b445fdc7df74f`, with state `closed`, cleanup `reaped`, retention `retained`, and blocker `none`. The external readiness digest is `effb48a9b5ecba238b45ef2cbacfc54ca0bde74fcf8211d55424e855687c7742`. The review digest is `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`.

The in-repo Track 11 readiness template stays `not-executed`. Its identity digest is `d72e8c713ee2738335752bce96e44fbdaeddbd87ffeedbb913f786d3bfe397d2`.

`deletionPerformed` is false. The cleanup and retention tokens above are the external diagnostic closeout's process cleanup and retention.

## Phase citations

Phase rows use status tokens committed on Track 8B and Track 8B-R1 records.

[track8b-stopped-closeout.json](../../candidates/authorization/track8b-stopped-closeout.json) supplies:

- `preflight` `passed`
- `one-token-smoke` `failed`
- `short-generation` `not-executed`
- `context-4096` `not-executed`
- `context-8192` `withheld`
- `corpus-evaluation` `not-executed`

[track8b-r1-corrected-closeout.json](../../candidates/authorization/track8b-r1-corrected-closeout.json) supplies `shortGeneration` `withheld`, `context4096` `withheld`, `context8192` `withheld`, and `corpusEvaluation` `not-started`. The `not-started` token is cited on phase `corpus-evaluation` with `sourceField` `corpusEvaluation`.

Template compatibility, dynamic-link precheck, and schema-diagnostic have no committed phase-status token in those records, so this closeout assigns none. Discovery, storage, and acquisition are not phase names in this record. The six-run diagnostic is preserved as the negative evidence above.

## Remaining authority

`selectionOutcome` is `no-selection`. `weightedScore` is null. `qualifyingCandidate` is false. `qualifyingCandidateCount` is 0. `furtherExecutionAuthorized` is false. `calibrationStatus` is `not-approved`. `comparisonWinner` is null. `productionReady` is false. `installationAuthorized` is false.

The provenance note is [track11-candidate-disposition.md](../provenance/track11-candidate-disposition.md).
