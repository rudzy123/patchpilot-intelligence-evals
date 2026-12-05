# Track 12G failure recovery

The 2026-12-05 result is `PREFLIGHT FAILED BEFORE APPROVAL`. That result does not authorize a retry, a replacement attempt, or another preflight under Track 12G. The acceptance record is [track12g-implementation-review.md](../provenance/track12g-implementation-review.md).

A failed preflight does not transfer bytes and does not create an attempt root. The checkpoint under `candidates/local-records/` is the evidence when the host command was able to seal one. `operatorApproval` stays `not-issued`. A failed preflight does not issue an attempt id. An issued attempt id stays unconsumed until a later approved stage, and this pre-approval stage does not consume it.

Do not delete historical candidate artifacts, the retained runtime, promoted data, or committed records. Do not chmod those roots in this Session. Cleanup stays unauthorized and is confined to a future attempt root that does not exist yet.

A route mismatch, short free space, manifest mismatch, digest mismatch, or body byte stops the Session before approval. There is no automatic retry and no replacement plan inside this preflight. Another attempt requires a new Session decision.

The procedure is [smollm3-track12g-acquisition.md](smollm3-track12g-acquisition.md). The architecture is [corrected-operator-controlled-acquisition.md](../architecture/corrected-operator-controlled-acquisition.md). Evidence is [track12g-acquisition-evidence.md](../provenance/track12g-acquisition-evidence.md).
