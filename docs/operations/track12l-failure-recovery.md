# Track 12L failure recovery

A failed preflight ends as `PREFLIGHT FAILED BEFORE APPROVAL`. That checkpoint is not approvable. `attemptId` stays `not-issued`. No runtime staging, candidate quarantine, verified, cache, or result root is created. Tasks 4 through 8 do not start.

The checkpoint under `candidates/local-records/` is the evidence when the host command sealed one. `operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. An issued attempt id, on the passed path only, stays unconsumed. This pre-approval stage does not consume it.

Do not delete historical candidate artifacts, the retained runtime, promoted data, or committed records. Do not chmod those roots in this Session. Cleanup stays unauthorized and is confined to a future attempt root that does not exist yet. Copy fallback stays prohibited.

A metadata mismatch, route mismatch, signed-query persistence, short free space, manifest mismatch, or body byte stops the Session before approval. There is no automatic retry. Another attempt requires a new Session decision.

The 2026-12-11 host preflight passed, so the pre-approval recovery path was not taken.

The later approved attempt stopped with `RUNTIME ACQUISITION FAILED` and failure code `provider-unresolved`. Its partial runtime staging tree is preserved. The empty candidate quarantine is preserved. Verified destinations were not created. Historical roots were not changed. Do not retry that attempt id, resume the archive, or start a candidate transfer under it.

The Principal Architect acceptance records that failure. The runtime archive, extracted library, and an independent dependency-closure read matched their sealed identities. The provider API binding stays unresolved. The absent OrtApi member does not classify `CPUExecutionProvider` as unavailable, and the versioned global symbol does not prove a safe invocation. Do not modify the Track 12L executor binding to bypass that check. Another transfer requires the prospective correction in the acceptance, a fresh plan, and a fresh operator checkpoint.

The procedure is [track12l-controlled-acquisition.md](track12l-controlled-acquisition.md). The architecture is [restored-source-controlled-acquisition.md](../architecture/restored-source-controlled-acquisition.md). Evidence is [track12l-acquisition-evidence.md](../provenance/track12l-acquisition-evidence.md). The acceptance is [track12l-implementation-review.md](../provenance/track12l-implementation-review.md). The live session record is [intelligence-track-12l.md](../execution-records/intelligence-track-12l.md).
