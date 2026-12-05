# Track 12F implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-05
- review authority: PatchPilot Principal Systems Architect
- verdict: `CORRECTED ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- session: `intelligence-track-12f`
- disposition: `corrected-acquisition-plan-sealed-awaiting-operator-approval`
- replacement plan schema: `corrected-acquisition-plan`
- replacement plan version: `1.0.0`
- replacement plan digest: `5ca967d251c984cab78bc7924c9df63b600d3b0e733944215678ca686a0aafe0`
- replacement checkpoint digest: `bbdcc137af2b461d401276d4379100d3d994c0ec7ab1355858b26e14034fd557`
- route-evidence digest: `6a530229aac48fba9ad0dccca566194ea914c1d8ad4f9596863d2e0468981204`
- historical-integrity-policy digest: `161070c30798b093d4155c08b62c3432d99cdd40999c3e5179738c9b974b1268`
- runtime-durability digest: `51ccf271307209a29cfffd88b0036dbd74372d30ab9ba1ca392e71005bbc133a`
- old-plan-disposition digest: `5e83a198d5bc39572f32259bae158b6ca4c8389f0dae40dd90f17b1aa97a3664`
- `operatorApproval`: `not-issued`
- `attemptId`: `not-issued`
- `payloadTransferAuthorized`: false
- `acquisitionAuthorized`: false
- `candidateExecuted`: false
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12f-implementation-review.json](../../candidates/authorization/track12f-implementation-review.json). Its schema is [track12f-implementation-review.schema.json](../../schemas/track12f-implementation-review.schema.json). Its `reviewDigest` is `27d11f04833bf9fd4c8f7c06604001bbfdb818f28e98b22844914a2b8bb97cc6`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The plan note is [track12f-corrected-plan.md](track12f-corrected-plan.md). The execution record is [intelligence-track-12f.md](../execution-records/intelligence-track-12f.md).

No payload body byte was accepted. No attempt id was issued. No external root was created. The fresh runtime was not acquired. No graph was loaded. No model session was created. Run was not invoked. Operator approval stays `not-issued`.

## Bound identities

- repository: `HuggingFaceTB/SmolLM3-3B-ONNX`
- revision: `583cadea149c60c0a737786f61ace5775e165d99`
- precision: `q4`
- format: `onnx`
- inventory digest: `b6876ab72b9faa17bd89a8d7a7615b8cc519101cf4764381d640f1470eee512f`
- inventory: exactly eight files and `2,854,440,223` bytes
- rendering protocol: `patchpilot-rendering-protocol-1.0.0`
- rendering digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`
- response governance: `response-contract-governance-1.0.0`

## Track 12D replacement boundary

The old plan digest is `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`. Its disposition status is `consumed` and `reusable` is false. The historical Track 12D plan record was not modified. That file still records `planStatus` `awaiting-operator-approval`, and it remains valid evidence. The old plan cannot authorize another preflight, attempt, route, or transfer. The replacement plan identity is separate and does not rewrite Track 12D. The disposition record does not contain the replacement plan digest.

## Route evidence and policy

The observation method is `HEAD`. Eight files were observed. Accepted body bytes are 0. Credentials were unused. Cookies were unused. No signed query was persisted. The normalization version is `route-normalization-1.0.0`.

A loop is a recurrence of the same normalized request identity within one file's chain. The sealed rule name is `revisit-of-normalized-request-identity`. Normalization lowercases the scheme and host, uses the effective port, removes dot segments from the path, compares the exact query in memory, and removes the fragment. Durable query data is `queryShape` only. A later GET must revalidate every hop before accepting body byte one. Route-class drift stops before body acceptance. The route observation does not itself authorize transfer.

### LFS payload route

The files are `onnx/model_q4.onnx`, `onnx/model_q4.onnx_data`, and `tokenizer.json`. The origin is the exact immutable `huggingface.co` URL. The status chain is 302 then 200. The terminal host is `us.aws.cdn.hf.co`. The path prefix is `xet-bridge-us`. The namespace is `686d355da82c4fc93d31c5d2`. One redirect is the maximum. `Accept-Ranges` is `bytes`. Content lengths are exact. The response ETag is the linked CDN object identity. That ETag is not the inventory upstream SHA-256. The sealed kind string is `sha256-etag` because the value is the terminal object id. It is not an inventory-hash claim.

### Git metadata route

The files are `tokenizer_config.json`, `chat_template.jinja`, `config.json`, `special_tokens_map.json`, and `generation_config.json`. The origin is the exact immutable `huggingface.co` URL. The status chain is 307 then 200. The terminal host is `huggingface.co`. The path prefix is `api/resolve-cache/models`. The repository, revision, and artifact path are preserved. One redirect is the maximum. Content lengths are exact. The Git ETag is the Git object identity. The query shape is `non-credential-etag-binding`. The query value is not stored.

### Failure codes

The distinct codes are `redirect-loop`, `redirect-limit`, `route-class-mismatch`, `unexpected-host`, `scheme-downgrade`, `path-identity-mismatch`, `content-length-mismatch`, and `terminal-status`.

Arbitrary subdomain suffix matching is false.

## Historical integrity

The payload manifest must remain unchanged. The evidence manifest must remain unchanged. The historical candidate is not mounted into a later acquisition sandbox. Under the fresh-runtime decision, the historical runtime is not mounted. Acquisition write authority over historical roots is false. Cleanup authority does not include historical roots. Cleanup is confined to the opened new-attempt directory identity. Parent traversal and symlink escape are rejected. Host write bits are observation only. Historical mutation is false. No chmod, touch, move, rewrite, or deletion occurred.

## Runtime durability and retention

The decision is `fresh-digest-identical-runtime-required`. The required version is ONNX Runtime v1.31.1. The historical runtime attempt is `rp-c2fe1c88f694fc1e`. The dependency closure is `7e86fd24935ac651811ab4ae7d00e471369109843fb947a2dfa9f5a5905b82dd`. The historical package and closure match. Byte identity was not remeasured in Track 12F. The historical runtime is not reused. The fresh runtime was not acquired in Track 12F. A later Session must acquire the exact digest-identical runtime under its own sealed authority. Fresh does not authorize a newer or compatible substitute.

The tmpfiles rule is `q /var/tmp 1777 root root 30d`. The cleanup timer is active. The last trigger is `2026-12-05 08:20:14 CST`. The next trigger is `2026-12-06 08:20:14 CST`. The earliest identified age eligibility is `2026-12-16` for 24 of 40 retained files. Per-file classification is unavailable. This review did not remeasure that aggregate by stating retained files. Host policy was not changed. No retained artifact was touched, moved, or chmodded. Retention does not block the replacement plan because historical runtime reuse is false.

## State machine

Pre-approval terminal outcomes are `approval-withheld`, `preflight-failed-before-approval`, and `retention-precondition-failed`.

The post-approval success path is `approved`, `transferring`, `transferred`, `verifying`, `verified-unsealed`, `inspecting`, `load-proof-pending`, `load-proof-passed`, `sealed`, `promotion-ready`, `promoted`.

Historical Track 12D state meanings remain unchanged. The historical name `preflight-failed` stays in the historical module and is rejected by the corrected machine.

## Parameterization

Reusable modules take candidate identity, inventory, storage policy, route hosts, and runtime facts from sealed records or invocation inputs. The new modules contain no contiguous `/var/tmp` or `/home` path, no delivery-host constant, no historical-attempt constant, and no authority-commit constant. Historical Track 12D and Track 12E modules remain unchanged for sealed reproducibility.

## Workflow governance

This review repeated a read-only ruleset GET and did not update the ruleset. The ruleset id is `26864084`. The name is `Require validation`. Enforcement is `active`. The observed update time is `2026-11-11T16:37:48.525-06:00`. The observed contexts are `Quality`, `Tests`, `Repository Contracts`, `Analyze`, `Dependency Review`, and an additional `CodeQL` context. Those observed contexts do not match the procedure's intended slash-form names. `workflowGovernanceIndexUpdated` is false. The committed index remains `not-applied`. Historical records were not rewritten. Required checks were not weakened. This residual does not block the plan.

## Residuals

These residuals stay explicit. They are not successful claims.

- Historical source constants remain only in sealed historical modules.
- The workflow index was not rewritten.
- Per-file retention classification was unavailable.
- The LFS ETag is not the inventory SHA-256.
- The Git query value was not persisted.

Repository Contracts validates this review and does not call Run. The architecture notes are [artifact-route-classes.md](../architecture/artifact-route-classes.md) and [historical-artifact-integrity.md](../architecture/historical-artifact-integrity.md). The operation note is [smollm3-corrected-acquisition-plan.md](../operations/smollm3-corrected-acquisition-plan.md).
