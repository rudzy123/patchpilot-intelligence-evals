# ONNX Runtime source preflight

This note records the Track 12H source decision. It does not authorize a download, an attempt, or a root.

The bound runtime remains ONNX Runtime `v1.31.1`, archive `onnxruntime-linux-x64-1.31.1.tgz`, archive SHA-256 `c849e36a1ef3e22d4ff217b9d1ce4a3cf5b9467b975610913ae959ad5b16bdc9`, and archive size `11413655`. The library remains `libonnxruntime.so.1.31.1`. Current official release metadata did not reconfirm that identity.

## Observed request

- API version: `2026-03-10`
- Accept: `application/vnd.github+json`
- Authentication: none
- URL: `https://api.github.com/repos/microsoft/onnxruntime/releases/tags/v1.31.1`
- Status: `404`
- Response bytes: `133`
- Response SHA-256: `010563d2cfb8f1e87f700936ce59ee3a33364da46e3db41b0049227918ece74d`
- Observed at: `2026-12-05T20:55:32Z`

The same API returned `404` for `https://api.github.com/repos/microsoft/onnxruntime`. The release HTML page and the repository HTML page also returned `404`. Those HTML bodies were not saved. Asset metadata was not requested because no asset ID was returned. The octet-stream transfer was not requested. The one-byte range probe was not requested.

## Later preflight

A later Session can acquire this runtime only after official release metadata returns the exact tag, one `uploaded` Linux x64 asset, the expected size, and a digest that is either absent or equal to the sealed SHA-256. Absence of an official digest keeps the sealed SHA-256 mandatory after transfer. A differing official digest stops the attempt.

The later binary request uses the asset API and `Accept: application/octet-stream`. It handles a direct `200` or one `302` to an exact host sealed before body byte one. Signed query values are not stored. `HEAD` on the browser download URL remains observational.

A live `Range: bytes=0-0` probe is a separate method. It requires the cap, redirect, redaction, and fail-closed rules in [github-release-asset-authority.md](../architecture/github-release-asset-authority.md) to be committed before the request. This Session does not authorize that probe.

## Authority

`operatorApproval` stays `not-issued`. `attemptId` stays `not-issued`. `payloadTransferAuthorized` stays false. `acquisitionAuthorized` stays false. `productionReady` stays false. The Track 12G checkpoint disposition is [track12g-checkpoint-disposition.json](../../candidates/authorization/track12g-checkpoint-disposition.json). The evidence note is [track12h-runtime-source-authority.md](../provenance/track12h-runtime-source-authority.md). The acceptance record is [track12h-implementation-review.md](../provenance/track12h-implementation-review.md).
