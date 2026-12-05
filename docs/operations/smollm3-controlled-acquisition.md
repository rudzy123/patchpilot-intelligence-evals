# SmolLM3 controlled acquisition

This procedure stops at the pre-transfer checkpoint. It does not transfer a file.

On 2026-12-05 the operator-host preflight failed closed. The verdict is `PREFLIGHT FAILED`. Do not rerun that preflight, change the route policy, chmod historical roots, issue an attempt id, create a root, or transfer payload bytes from this result. The acceptance record is [track12e-implementation-review.md](../provenance/track12e-implementation-review.md).

1. Confirm the plan digest `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0` in [smollm3-acquisition-plan.json](../../candidates/authorization/smollm3-acquisition-plan.json).
2. Confirm the Track 12D checkpoint digest `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`. `operatorApproval` is `not-issued`.
3. Run `uv run patchpilot-evals track12e-acquisition-preflight-validation`. That command reads the canonical record and does not contact a network.
4. On the operator host, run `uv run patchpilot-evals track12e-host-preflight`. The command uses `HEAD`, accepts no response body, and writes the checkpoint under `candidates/local-records/`.
5. Read the checkpoint. Approval stays `not-issued` until Rudolf records an approval bound to the plan digest, checkpoint digest, attempt id, roots, delivery route, free-space observation, and runtime identities.
6. Stop. Do not create a cache, quarantine root, verified root, or result root. Do not load a graph, create a model session, or call `Run`.

A delivery host other than the sealed host, a second redirect, a content-length mismatch, or a body byte fails the preflight. The failed checkpoint does not issue an attempt id. Recovery is [track12e-failure-recovery.md](track12e-failure-recovery.md). The architecture is [operator-controlled-candidate-acquisition.md](../architecture/operator-controlled-candidate-acquisition.md). The Track 12D runbook remains [smollm3-acquisition-runbook.md](smollm3-acquisition-runbook.md).
