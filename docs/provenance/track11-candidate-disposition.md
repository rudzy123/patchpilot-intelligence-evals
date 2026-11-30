# Track 11 candidate disposition

This note records the candidate lifecycle closeout. The episode is closed as reviewed. The sealed disposition is `candidate-rejection-withheld`. The rejection reason is `not-applicable`. Rejection was not sealed, so rejection-reconsideration is `not-applicable`.

The structured record is [candidate-lifecycle-closeout.json](../../candidates/authorization/candidate-lifecycle-closeout.json). Its `identityDigest` is `5fbf18cbdef79d99535c7432a23880650e65c10ec89af24b71261b64a6ad096c`. The architecture note is [candidate-lifecycle-closure.md](../architecture/candidate-lifecycle-closure.md).

Candidate identity:

- model: `LiquidAI/LFM2.5-1.2B-Instruct`
- source revision: `b9d816ab510f9a28dca37cb182e9da8b0226e13c`
- ONNX revision: `10f72e70abf67ac0fd7ebf15bc5854726891d864`
- candidate attempt: `cd-20b7ceee37a62cba`
- runtime attempt: `rp-c2fe1c88f694fc1e`
- precision: `FP32`
- runtime: `v1.31.1`

The Track 10A plan digest `7d90e79de202949231319b2c863a2d99b5aaed4edb1d87e0cf57673cdc9bec75` is consumed and non-reusable in this closeout only. The committed plan file stays `not-executed`. The committed approval stays `not-approved`. `replacementPlanDigest` is `not-issued`. No plan, approval, or result root is created here. `resultRootClass` is `schema-diagnostic-result`.

Positive evidence preserved:

- same-filesystem atomic promotion `passed`
- cold 4,096 `7284371456`, warm 4,096 `8511131648`
- cold 8,192 `9816231936`, warm 8,192 `12271669248`
- ceiling `12884901888`, headroom `613232640`
- source label `within-ceiling`
- review label `within-ceiling-with-limited-headroom`
- one candidate process `mandatory`
- candidate loaded, generation observed, observed `realModelExecuted` true
- external sealed files were not rewritten, and `externalSealedRealModelExecuted` is false

Memory review identity digest `47d8dc74f738d043a3fa58c40f936e3c9148ba88c45bb9e2cf1b23c0172796f2`. Source memory conclusion identity digest `400b520b6d6c404415143ba8f9dbac31a2788f5d2864622281d213d7b24f328b`.

Negative evidence preserved from [track10a-schema-diagnostic-evidence.md](track10a-schema-diagnostic-evidence.md): six qualifying `candidate-output` schema failures, six categories, zero schema-valid responses, threshold met, conclusion `systematic-schema-failure-established`, response shapes `divergent`. The closeout seals the six run identifiers, their stdout and extracted digests, and the empty-stderr digest `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. Response bodies are omitted.

The Track 9A ground stdout digest `b28e9aa7f5db74d23040d9b3045b5fc927bc2289378bb6bf676e4568ec20b0b9` is a different run and is omitted. The Track 10A ground stdout digest is `41457e4ef55a16fb0d98d79ce817684a31cbec55e4ca214b734dfe8c0a7f65e7`.

External summary `65e5644e9b335f01aca61a1b0eed520f59e7c97a0a5bd3c3a2db68d65c614063`. External closeout `0dc4601b10200f6f586918f7dcecaee00b0dbbc4aac86136176b445fdc7df74f`. External readiness `effb48a9b5ecba238b45ef2cbacfc54ca0bde74fcf8211d55424e855687c7742`. Review `da238fecf4d10195637bca3e3c973735e8ecfc9db5a03ea95a7bc4d0c5426749`. The in-repo readiness template stays `not-executed`, identity digest `d72e8c713ee2738335752bce96e44fbdaeddbd87ffeedbb913f786d3bfe397d2`.

`deletionPerformed` is false. External closeout cleanup is `reaped` and retention is `retained`.

`weightedScore` is null. `qualifyingCandidate` is false. `qualifyingCandidateCount` is 0. `selectionOutcome` is `no-selection`. `furtherExecutionAuthorized` is false. `calibrationStatus` is `not-approved`. `comparisonWinner` is null. `productionReady` is false.

Another execution of these immutable revisions requires a future explicit Session and a material change. Prompt-only retries do not qualify.
