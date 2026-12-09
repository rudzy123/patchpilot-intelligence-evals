# Restored ONNX Runtime v1.31.1 source authority

Track 12J revalidates the restored official ONNX Runtime v1.31.1 release through JSON metadata. The metadata record is [onnxruntime-v1311-restored-metadata.json](../../candidates/authorization/onnxruntime-v1311-restored-metadata.json). The authority record is [onnxruntime-v1311-source-authority.json](../../candidates/authorization/onnxruntime-v1311-source-authority.json). Both keep `reviewStatus` `pending-principal-architect-review`. The acceptance is [track12j-implementation-review.md](../provenance/track12j-implementation-review.md). Its review status is `accepted-by-principal-systems-architect`. Its `reviewDigest` is `5bba2ed85d68b9d01c529ba3ecd20edc9e6d7c68c79dee57084c615f52eb18fa`, produced by `review_digest`. The deciding gate is `tag-commit-unresolved`. `runtimeSourceAuthoritySealed` stays false. The session note is [track12j-runtime-source-confirmation.md](../provenance/track12j-runtime-source-confirmation.md). The execution record is [intelligence-track-12j.md](../execution-records/intelligence-track-12j.md).

## Metadata routes

The release route is `GET /repos/microsoft/onnxruntime/releases/tags/v1.31.1` on `api.github.com`. The asset route is `GET /repos/microsoft/onnxruntime/releases/assets/679207935` on `api.github.com`. Both use `Accept: application/vnd.github+json` and `X-GitHub-Api-Version: 2026-03-10`. On 2026-12-09 each route returned terminal JSON HTTP 200. The selected API version was `2026-03-10`. The media type was `github.v3; format=json`. No credential was sent. No redirect was followed. No signed query was stored.

Official release documentation describes `target_commitish` as a branch or commit SHA. The published release schema has no separate resolved-commit field. Official asset documentation returns asset metadata for the JSON accept header. Binary content uses `Accept: application/octet-stream`, which this Session did not send. `browser_download_url` is future binary identity. The browser URL was not requested.

## Observed identity

Release `424667771`, node `RE_kwDOCVq1mM4ZT-p7`, tag `v1.31.1`, is named `ONNX Runtime v1.31.1`. `draft` is false. `prerelease` is false. `immutable` is false. `target_commitish` is `rel-1.31.1`, and that value is not a commit SHA. The release object and the asset object both omit commit `6af1a932e2286d5c58166085d24c68783033edee`.

The release lists 10 assets. The exact name `onnxruntime-linux-x64-1.31.1.tgz` occurs once, as asset `679207935`. The asset endpoint returns the same id, node `RA_kwDOCVq1mM4oe-P_`, name, state `uploaded`, content type `application/x-compressed`, size 11,413,655, and digest `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`. That digest matches the sealed archive. The API URL and browser URL match the repository, tag, asset id, and file name, with an empty query. The release response is 18,112 bytes. The asset response is 1,507 bytes. Accepted body bytes are 0.

The library SHA-256, dependency closure, and `CPUExecutionProvider` remain the bound contract. Release metadata does not reconfirm them.

## Authority

The disposition is `blocked-by-unresolved-authority`. The verdict is `BLOCKED BY UNRESOLVED AUTHORITY`. The blocking code is `tag-commit-unresolved`. `runtimeSourceAuthoritySealed` stays false. `authorityVersion` stays `not-issued`. A corrected acquisition-plan update stays unauthorized. `payloadTransferAuthorized` stays false.

Because `immutable` is false, the sealed revalidation contract requires a future acquisition preflight to match every one of these fields before body byte one:

- release ID `424667771`
- tag target commit `6af1a932e2286d5c58166085d24c68783033edee`
- asset ID `679207935`
- asset name `onnxruntime-linux-x64-1.31.1.tgz`
- state `uploaded`
- size `11413655`
- official digest `sha256:c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`
- exact CPU asset uniqueness `1`
- draft `false`
- prerelease `false`

A branch name does not satisfy the tag target. Any drift, or an unsealed authority record, keeps body byte one unauthorized. The source-authority digest excludes retrieval timestamps, transient headers, rate-limit fields, host identity, local paths, and operator identity.

Track 12H stays `RUNTIME ASSET OFFICIALLY UNAVAILABLE`. Its records were recomputed and were not rewritten. The Track 12G checkpoint `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433` stays non-approvable and non-reusable. Restored metadata does not resurrect it.

`operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `acquisitionAuthorized` stays false. `selectionOutcome` stays `no-selection`. `productionReady` stays false. `runtimeQualificationAuthorized` stays false.
