# Corrected SmolLM3 acquisition plan

`corrected-acquisition-plan-validation` reads the sealed replacement plan, checkpoint, route evidence, and historical-integrity policy. It does not transfer a payload, create a root, issue an attempt, load a graph, create a model session, or call Run. It is safe for Repository Contracts.

The plan schema is `corrected-acquisition-plan` version `1.0.0`. The plan digest is `5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0`. The checkpoint digest is `bbdcc137af2b461d401276d4379100d3d994c0ec7ab1355858b26e14034fd557`. `operatorApproval` is `not-issued`. `attemptId` is `not-issued`. `payloadTransferAuthorized` is false. Actual free space and proposed roots stay `pending`.

The Track 12D plan `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` is consumed and non-reusable. Its file is unchanged. The runtime decision is `fresh-digest-identical-runtime-required`. This session does not copy or acquire that runtime.

Pre-approval may end at `approval-withheld`, `preflight-failed-before-approval`, or `retention-precondition-failed`. The historical state name `preflight-failed` is not reused for that outcome. Transfer starts only after `approved`.

Route classes and the loop rule are in [artifact-route-classes.md](../architecture/artifact-route-classes.md). Historical controls are in [historical-artifact-integrity.md](../architecture/historical-artifact-integrity.md). The session note is [track12f-corrected-plan.md](../provenance/track12f-corrected-plan.md).
