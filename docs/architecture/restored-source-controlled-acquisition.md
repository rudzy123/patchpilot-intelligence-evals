# Restored-source controlled acquisition

Track 12L binds the sealed ONNX Runtime v1.31.1 source authority into one replacement acquisition plan. The plan digest is `a521a1342f7325f51a0547e3b0ff6f93dd779544cf0301be984750ce816dc91e`. The canonical preflight identity digest is `b59e1acea23fef632a873ad9bfc5e878830c8da9cc175865acbd6f8504e6835b`.

The source-authority digest is `4fc336e6466ca4abb3bcbb4b4032d85a4598ccc36ba503aedb6c292feb816bc8`. The evidence-set digest is `0f4d521ad1f159559a9750be99a41a8d6f8f1729ebc03fda0ad943fe4a56608d`. The revalidation contract stays the Track 12K contract. Tag `v1.31.1` is lightweight, the commit is `6af1a932e2286d5c58166085d24c68783033edee`, and the release is not immutable. `target_commitish` `rel-1.31.1` is not tag authority. The candidate inventory digest is `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`. The rendering-protocol digest is `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`.

The committed plan is [restored-source-acquisition-plan.json](../../candidates/authorization/restored-source-acquisition-plan.json). The committed preflight authority is [restored-source-preflight.json](../../candidates/authorization/restored-source-preflight.json). That authority record stores `attemptId` `not-issued`, zero body bytes, and no host path, device id, or free-space value. `hostEvidenceCommitted` stays false.

The operator-host checkpoint is written only under `candidates/local-records/`, which Git ignores. It is the approval-binding record for this machine. Repository Contracts validates the two canonical records and does not run the host command. The host command revalidates official GitHub JSON metadata, sends `HEAD` on the approved runtime and candidate routes, and accepts zero binary body bytes. Signed query values are not written.

Historical payload and evidence manifests are hashed for comparison. Hashing does not mount the historical candidate and does not load the runtime library. The mount list stays empty and runtime reuse stays false. The policy is [historical artifact integrity](historical-artifact-integrity.md). Route classes stay the sealed [artifact route classes](artifact-route-classes.md). Tag resolution stays the sealed [GitHub tag-target authority](github-tag-target-authority.md).

Free space must meet the sealed floor plus one fresh runtime staging copy plus the sealed reserve. Proposed roots stay absent until a later approval. Promotion pairs must share the parent device. Cleanup stays confined to a future attempt prefix. No graph is loaded, no model session is created, and `Run` is not called.

`operatorApproval` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false.

The 2026-12-11 host preflight passed before approval. The local checkpoint remains outside Git. The committed plan field `operatorApproval` stays `not-issued`. One later approved attempt consumed that attempt id, transferred the sealed runtime archive, and stopped with `RUNTIME ACQUISITION FAILED` before candidate transfer, graph inspection, session creation, or `Run`. The session evidence is [track12l-acquisition-evidence.md](../provenance/track12l-acquisition-evidence.md).

The procedure is [track12l-controlled-acquisition.md](../operations/track12l-controlled-acquisition.md). Recovery is [track12l-failure-recovery.md](../operations/track12l-failure-recovery.md). The live session record is [intelligence-track-12l.md](../execution-records/intelligence-track-12l.md).
