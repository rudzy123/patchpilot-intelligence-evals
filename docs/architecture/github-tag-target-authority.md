# ONNX Runtime v1.31.1 tag-target authority

Track 12K resolves `refs/tags/v1.31.1` through official GitHub Git metadata and seals runtime-source authority. The evidence record is [onnxruntime-v1311-tag-target-evidence.json](../../candidates/authorization/onnxruntime-v1311-tag-target-evidence.json). The authority record is [onnxruntime-v1311-sealed-source-authority.json](../../candidates/authorization/onnxruntime-v1311-sealed-source-authority.json). Both keep `reviewStatus` `pending-principal-architect-review`. The acceptance is [track12k-implementation-review.md](../provenance/track12k-implementation-review.md). Its review status is `accepted-by-principal-systems-architect`. Its `reviewDigest` is `8a484db094756f895c740f4617347eb33eaafe194493b20b6cf9e1932c3af40d`, produced by `review_digest`. The session note is [track12k-tag-target-authority.md](../provenance/track12k-tag-target-authority.md). The execution record is [intelligence-track-12k.md](../execution-records/intelligence-track-12k.md). The specification is [intelligence-track-12k.md](../specs/intelligence-track-12k.md).

## Reference chain

The reference route is `GET /repos/microsoft/onnxruntime/git/ref/tags/v1.31.1` on `api.github.com`. The commit route is `GET /repos/microsoft/onnxruntime/git/commits/6af1a932e2286d5c58166085d24c68783033edee`. Official REST documentation for those routes, and for a tag object, a release by tag, and a release asset, was requested from `docs.github.com` and each documentation URL returned HTTP 200. The selected API version is `2026-03-10`. The accept header is `application/vnd.github+json`. The media type is `github.v3; format=json`. No credential was sent. No redirect was followed.

On 2026-12-10 the reference response was HTTP 200 JSON. `ref` is `refs/tags/v1.31.1`. The object type is `commit` and the object SHA is `6af1a932e2286d5c58166085d24c68783033edee`. That object type is a lightweight tag. No tag-object request was made. The visited-SHA set is empty. The peel depth is 0 of the maximum 3. No cycle was observed.

The commit endpoint returned the same SHA. The tree is `09cbb8c89aa69e1c8dfbcc1779e36335f9b679fc`. The parent is `402979ac1bef89dcd55add41eaa7277c407599eb`. Verification status is verified and the reason is `valid`. The mutable branch `rel-1.31.1` remains the release `target_commitish`. Official release schema text describes `target_commitish` as a commitish. It is corroboration only and is not tag authority.

## Release and asset

In the same evidence set, release `424667771` and asset `679207935` returned HTTP 200 JSON. The tag is `v1.31.1`. `draft` is false. `prerelease` is false. `immutable` is false. The release lists 10 assets. The exact name `onnxruntime-linux-x64-1.31.1.tgz` occurs once, as asset `679207935`. The asset endpoint returns the same id, name, state `uploaded`, content type `application/x-compressed`, size 11,413,655, and digest `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`. Accepted body bytes are 0. No bounded-range request was performed. `Accept: application/octet-stream` was not sent.

The raw release response is 18,112 bytes and the raw asset response is 1,507 bytes. Those lengths match the Track 12J responses. The response SHA-256 values differ from Track 12J. The sealed identity fields match. `download_count` stays outside the identity digests and inside the raw response hashes.

The library SHA-256, dependency closure, and `CPUExecutionProvider` remain the bound contract. This metadata does not reconfirm them.

## Authority

The disposition is `runtime-source-authority-sealed`. The verdict is `RUNTIME SOURCE AUTHORITY SEALED`. The deciding gate is `all-identities-agree`. `runtimeSourceAuthoritySealed` is true. `authorityVersion` is `sealed-runtime-source-authority-1.0.0`. `correctedAcquisitionPlanUpdateAuthorized` stays false. `payloadTransferAuthorized` stays false. `planDigest` stays `not-issued`.

Because `immutable` is false, a future acquisition checkpoint must revalidate the sealed reference, commit, release, and asset identities immediately before approval. Any drift stops before body byte one. The sealed reference identity is the lightweight object type `commit`, object SHA `6af1a932e2286d5c58166085d24c68783033edee`, and zero tag objects. A later annotated tag, a different commit, or a release or asset field change stops the checkpoint. This Session accepts no body byte.

Track 12H stays `RUNTIME ASSET OFFICIALLY UNAVAILABLE`. Track 12I stays `wait-for-exact-runtime-restoration`. Track 12J stays `BLOCKED BY UNRESOLVED AUTHORITY` with deciding gate `tag-commit-unresolved`. Those records were recomputed and were not rewritten. The Track 12G checkpoint `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433` stays non-approvable and non-reusable.

`operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. `runtimeQualificationAuthorized` stays false.
