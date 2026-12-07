# GitHub release asset authority

Track 12H separates official release metadata, asset metadata, future binary transfer, and a proposed one-byte range probe. The sealed observation is [onnxruntime-release-metadata.json](../../candidates/authorization/onnxruntime-release-metadata.json). The withheld decision is [onnxruntime-source-authority.json](../../candidates/authorization/onnxruntime-source-authority.json).

## Metadata

A release identity request uses `GET /repos/{owner}/{repo}/releases/tags/{tag}` with `Accept: application/vnd.github+json` and `X-GitHub-Api-Version: 2026-03-10`. Official API version documentation names `2026-03-10` as a supported version and keeps `2022-11-28` supported through 10 March 2028. The metadata route is `github-release-metadata`: host `api.github.com`, terminal JSON `200`. A `404` leaves the route unestablished.

An asset identity request uses `GET /repos/{owner}/{repo}/releases/assets/{asset_id}` with the same JSON accept header. That route is `github-release-asset-api`, keyed by the exact asset ID. Track 12H received no asset ID.

The release object can carry `created_at`, `published_at`, and `updated_at`. Each asset can carry `state` `uploaded` or `open`, `content_type`, `size`, `browser_download_url`, and `digest`. `digest` is a string or null. A null or omitted digest keeps the preexisting sealed SHA-256 in force and requires a local streaming SHA-256 after a future transfer. A published digest that differs from that sealed SHA-256 is `fresh-runtime-identity-conflict`.

## Binary transfer

Official asset documentation says that downloading binary content sets `Accept: application/octet-stream`. The API may redirect the client or stream the bytes directly. A client handles `200` and `302`. Public assets may be requested without authentication. That behavior is the `github-release-binary` route. It is a future transfer method. Track 12H did not send that request.

A direct `200` stays on the exact asset API URL. One `302` is the redirect limit. The next host must be an exact observed host. Suffix matching is rejected. A signed query is removed before any durable record. A later transfer revalidates every hop before accepting body byte one.

## Browser URL and bounded range

`browser_download_url` is identity metadata. Official asset documentation describes fetching that URL from a browser. It does not make `HEAD` a required preflight. A `HEAD` status, including `404`, does not prove that the asset is absent or present.

The asset documentation retrieved for this Session does not define `Range`, `206`, or `Content-Range`. A one-byte probe is therefore a proposed method, not an observed GitHub requirement. A live `Range: bytes=0-0` request is permitted only after the endpoint, asset ID, one-byte cap, ignored-range abort, redirect checks, signed-query redaction, and approved statuses `206`, `302`, and documented `200` are already committed and validated. The SHA-256 of that one byte is transport evidence. It is not the archive digest. Track 12H did not perform the request.

## This Session

`microsoft/onnxruntime` tag `v1.31.1` returned `404`. The repository endpoint returned `404` on the same API version. No delivery host was observed. No route class is established. The disposition is `runtime-asset-officially-unavailable`. Transfer stays unauthorized. The preflight boundary is [onnxruntime-source-preflight.md](../operations/onnxruntime-source-preflight.md). The acceptance record is [track12h-implementation-review.md](../provenance/track12h-implementation-review.md).
