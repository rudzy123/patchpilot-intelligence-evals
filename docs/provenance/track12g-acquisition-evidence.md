# Track 12G acquisition evidence

This record covers the pre-approval stage. It does not authorize payload transfer, root creation, graph load, a model session, or `Run`.

The canonical authority record is [corrected-acquisition-preflight.json](../../candidates/authorization/corrected-acquisition-preflight.json). Its identity digest is `bc36d5cd57651a9b4d9114cfc8d7760f3420cdfee29ecbdfb4a5f576d17a07a0`. `operatorApproval` stays `not-issued`. `attemptId` stays `not-issued` on that record. `payloadBodyBytesAccepted` stays 0. `hostEvidenceCommitted` stays false.

On 2026-12-05 the operator-host preflight stopped before approval. The host checkpoint state is `preflight-failed-before-approval`. `preflightStatus` is `failed`. The failure codes are `route-class-mismatch` and `terminal-status`. The eight candidate routes matched the sealed classes with zero accepted body bytes. The official runtime archive `HEAD` returned 404 with content-length 9, and the release-page `HEAD` returned 404. No payload body was accepted. No attempt id was issued. No root was created. The host checkpoint digest is `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433`. The checkpoint remains outside Git.

The acceptance record is [track12g-implementation-review.md](track12g-implementation-review.md). Review status is `accepted-by-principal-systems-architect`. Its `reviewDigest` is `34501d823618c8f6cdf053008a39334fbf43968e47c68c885e7f50f67ba41a79`, produced by `review_digest`. This note is not that acceptance record. The verdict is `PREFLIGHT FAILED BEFORE APPROVAL`. The failed checkpoint cannot receive operator approval. Preflight must not be rerun under Track 12G.

The procedure is [smollm3-track12g-acquisition.md](../operations/smollm3-track12g-acquisition.md). The architecture is [corrected-operator-controlled-acquisition.md](../architecture/corrected-operator-controlled-acquisition.md). Recovery is [track12g-failure-recovery.md](../operations/track12g-failure-recovery.md). The live session record is [intelligence-track-12g.md](../execution-records/intelligence-track-12g.md).
