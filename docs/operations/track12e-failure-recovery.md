# Track 12E failure recovery

A failed preflight does not transfer bytes and does not create an attempt root. The checkpoint under `candidates/local-records/` is the evidence. `operatorApproval` stays `not-issued`. No attempt id from a failed preflight is issued, and a consumed attempt id cannot be reused.

Do not delete historical candidate artifacts, the retained runtime, promoted data, or committed records. Do not chmod those roots in this Session. Cleanup stays unauthorized and is confined to a future attempt root that does not exist yet.

A route mismatch, short free space, writable historical root, digest mismatch, or body byte stops the Session. There is no automatic retry and no replacement plan. Another attempt requires a new Session, a new plan digest, and a new operator approval.

The 2026-12-05 result is `PREFLIGHT FAILED`. That result does not authorize a retry. The acceptance record is [track12e-implementation-review.md](../provenance/track12e-implementation-review.md).

The procedure is [smollm3-controlled-acquisition.md](smollm3-controlled-acquisition.md). The Track 12D recovery rules remain [acquisition-crash-recovery.md](acquisition-crash-recovery.md).
