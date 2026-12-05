# Track 12D acquisition plan

Session `intelligence-track-12d` prepares one immutable acquisition plan for the pinned SmolLM3 q4 identity. It does not transfer a payload, create a root, load a graph, create a session, or call Run.

The plan digest is `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`. The checkpoint digest is `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`. `planStatus` is `awaiting-operator-approval`. `operatorApproval` is `not-issued`. `payloadBytesTransferred` is 0. `externalRootCreated` is false. Actual free space is pending.

`acquisitionAuthorized` stays false. `payloadTransferAuthorized` stays false. `candidateExecuted` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false.

The disposition is `acquisition-plan-sealed-awaiting-operator-approval`. During graph inspection and no-Run load proof the candidate is a verified-unsealed quarantine candidate. The order is transfer, byte verification, verified-unsealed quarantine state, graph inspection, no-Run load proof, verification seal, promotion-ready, and atomic promotion. That clarification does not change the plan digest or the checkpoint digest. This note is not an acceptance record and does not issue operator approval. The acceptance record is [track12d-implementation-review.md](track12d-implementation-review.md).

The plan is described in [smollm3-controlled-acquisition.md](../architecture/smollm3-controlled-acquisition.md). The operator steps are in [smollm3-acquisition-runbook.md](../operations/smollm3-acquisition-runbook.md).
