# Operator-controlled candidate acquisition

Track 12E keeps the sealed Track 12D plan unchanged and separates canonical authority from machine-specific evidence.

The canonical record is [acquisition-preflight.json](../../candidates/authorization/acquisition-preflight.json). It binds the plan digest, the Track 12D checkpoint digest, the Track 12D review digest, and the rendering-protocol digest. `operatorApproval` stays `not-issued`. `payloadBytesTransferred` stays 0. `hostEvidenceCommitted` stays false. Host paths, device ids, free-space values, and attempt entropy are not fields of that record.

The operator-host checkpoint is written only under `candidates/local-records/`, which Git ignores. That file is the pre-transfer checkpoint. It records the observed route, free space, root proof, runtime identity, and attempt id. Repository Contracts validates the canonical record and does not run the host command.

The host command sends `HEAD` and does not read a response body. A signed redirect query is used only to observe headers and is not written into the checkpoint. No attempt, quarantine, verified, cache, or result root is created before approval. No graph is loaded, no model session is created, and `Run` is not called.

The procedure is [smollm3-controlled-acquisition.md](../operations/smollm3-controlled-acquisition.md). Recovery is [track12e-failure-recovery.md](../operations/track12e-failure-recovery.md). The sealed plan remains [smollm3-controlled-acquisition.md](smollm3-controlled-acquisition.md).

On 2026-12-05 the operator-host preflight failed closed. The acceptance record is [track12e-implementation-review.md](../provenance/track12e-implementation-review.md). That acceptance does not change the sealed route policy.
