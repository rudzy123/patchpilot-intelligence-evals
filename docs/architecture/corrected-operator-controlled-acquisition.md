# Corrected operator-controlled acquisition

Track 12G keeps the sealed Track 12F plan unchanged and separates canonical authority from machine-specific evidence.

The canonical record is [corrected-acquisition-preflight.json](../../candidates/authorization/corrected-acquisition-preflight.json). It binds the corrected plan digest, the corrected checkpoint digest, the route-evidence digest, the historical-integrity digest, the runtime-durability digest, the Track 12F review digest, the inventory digest, and the rendering-protocol digest. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadBodyBytesAccepted` stays 0. `hostEvidenceCommitted` stays false. Host paths, device ids, free-space values, and attempt entropy are not fields of that record.

The operator-host checkpoint is written only under `candidates/local-records/`, which Git ignores. That file is the pre-transfer checkpoint. It records the observed routes, free space, proposed roots, historical manifest digests, runtime identity, and the fresh attempt id. Repository Contracts validates the canonical record and does not run the host command.

The host command sends `HEAD` and does not read a response body. A signed redirect query is used only to choose the next request and is not written into the checkpoint. Route classes stay the sealed [artifact route classes](artifact-route-classes.md): three `lfs-payload` routes and five `git-metadata` routes, one redirect maximum, and a loop defined as a repeated normalized request identity.

Historical payload and evidence manifests are hashed for comparison. Hashing does not mount the historical candidate and does not select the historical runtime. The sandbox mount list stays empty and runtime reuse stays false. The policy is [historical artifact integrity](historical-artifact-integrity.md).

Free space must meet the corrected plan floor plus one fresh runtime staging copy plus the sealed reserve. The runtime decision stays `fresh-digest-identical-runtime-required`. The archive digest stays unverified until a later approved transfer. Proposed roots stay absent until approval. No graph is loaded, no model session is created, and `Run` is not called.

On 2026-12-05 the operator-host preflight failed closed before approval. The deciding gate is `fresh-runtime-route-unavailable`. The acceptance record is [track12g-implementation-review.md](../provenance/track12g-implementation-review.md). That acceptance does not change the sealed route classes or authorize a retry.

The procedure is [smollm3-track12g-acquisition.md](../operations/smollm3-track12g-acquisition.md). Recovery is [track12g-failure-recovery.md](../operations/track12g-failure-recovery.md). The sealed plan remains [smollm3-corrected-acquisition-plan.md](../operations/smollm3-corrected-acquisition-plan.md). The session evidence is [track12g-acquisition-evidence.md](../provenance/track12g-acquisition-evidence.md).
