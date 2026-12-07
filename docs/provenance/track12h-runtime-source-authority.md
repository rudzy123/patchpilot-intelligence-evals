# Track 12H runtime source authority

The disposition is `runtime-asset-officially-unavailable`. The verdict is `RUNTIME ASSET OFFICIALLY UNAVAILABLE`. `runtimeSourceAuthoritySealed` stays false. `authorityVersion` stays `not-issued`.

The acceptance record is [track12h-implementation-review.md](track12h-implementation-review.md). Review status is `accepted-by-principal-systems-architect`. Its `reviewDigest` is `eadc58878d7bdbc1580a32d4f7d7088377010bcacc958c3637b7caa18ef502fd`, produced by `review_digest`. This note is not that acceptance record. The release-metadata, source-authority, and checkpoint-disposition records keep `reviewStatus` `pending-principal-architect-review`. This acceptance does not rewrite them.

On 2026-12-05 the release-by-tag request for `microsoft/onnxruntime` tag `v1.31.1` returned `404`. The request used `Accept: application/vnd.github+json`, `X-GitHub-Api-Version: 2026-03-10`, and no authentication. GitHub selected API version `2026-03-10`. The response body is 133 bytes and its SHA-256 is `010563d2cfb8f1e87f700936ce59ee3a33364da46e3db41b0049227918ece74d`. The response message is `Not Found`. The documentation URL is `https://docs.github.com/rest/releases/releases#get-a-release-by-tag-name`.

An earlier request that sent API version `2022-11-28` at `2026-12-05T20:50:45Z` was selected as `2022-11-28` and returned the same response body. That request is correlation. The authoritative request is the `2026-03-10` observation at `2026-12-05T20:55:32Z`.

The repository endpoint `https://api.github.com/repos/microsoft/onnxruntime` returned `404` on the same API version. That body is 118 bytes and its SHA-256 is `4f50e254a719a6b1b06b529bdaa08980e4acf0878aad0090cba7771f6ebdf0b9`. No alternate repository was adopted.

The release page `https://github.com/microsoft/onnxruntime/releases/tag/v1.31.1` returned HTML `404`. The repository page returned HTML `404`. Both titles were `Page not found · GitHub · GitHub`. The HTML bodies were not saved. Their role is corroboration.

No release ID, asset ID, asset name, size, state, browser URL, or official digest was returned. The preexisting archive SHA-256 `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9` stays in force and was not overwritten. Official digest status is `not-published`. Comparison to the sealed digest is `not-comparable`.

Asset metadata `GET` was not performed. The octet-stream transfer was not performed. Official asset documentation says that transfer may return `200` or `302` and that public assets may be requested without authentication. `HEAD` is not a required method. The Track 12G browser `HEAD` status `404` stays observational. A live `Range: bytes=0-0` request was not performed: the release was not found, no asset ID exists, and the one-byte method was not already committed and validated.

Accepted archive body bytes are 0. Accepted candidate payload bytes are 0. The release metadata response is 133 bytes. Signed query values were not persisted.

The metadata digest is `12410631c3db72f26c393ca55ee9efab58c182d5deec54c45e472293982dcf39`. The route-policy digest is `643c0f3e9f6ee3a01c9f0b5bd02bca0827d8698ac1dc06a5f506f236b5630f75`. The source-authority digest is `18b83182066ab756c428043960c6eeaadc37339cfd0a7932d9fde154a11347ca`. The asset-metadata digest stays `not-issued`.

The Track 12G checkpoint `0af18654b6d9e5bbda1493ead15436e1e0390ccbbb76a14bb33115c73cca3433` is non-approvable and non-reusable. The disposition digest is `ba4124e07cd85b40614508117bb860c39ac8e29f43cca6c78deb90e7e911413b`. The historical review digest remains `34501d823618c8f6cdf053008a39334fbf43968e47c68c885e7f50f67ba41a79`. The historical review file was not modified. No attempt was issued.

`operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `candidateExecuted` stays false. `empiricalScreenPassed` stays false. `weightedScore` stays null. `selectionOutcome` stays `no-selection`. `calibrationStatus` stays `not-approved`. `comparisonWinner` stays null. `productionReady` stays false. `graphLoaded` stays false. `modelSessionCreated` stays false. `runInvoked` stays false.

No replacement acquisition plan was issued. A later attempt cannot reuse the failed checkpoint. This record does not authorize that later plan.

The metadata record is [onnxruntime-release-metadata.json](../../candidates/authorization/onnxruntime-release-metadata.json). The authority record is [onnxruntime-source-authority.json](../../candidates/authorization/onnxruntime-source-authority.json). The checkpoint disposition is [track12g-checkpoint-disposition.json](../../candidates/authorization/track12g-checkpoint-disposition.json). The route note is [github-release-asset-authority.md](../architecture/github-release-asset-authority.md). The preflight note is [onnxruntime-source-preflight.md](../operations/onnxruntime-source-preflight.md). The execution record is [intelligence-track-12h.md](../execution-records/intelligence-track-12h.md).
