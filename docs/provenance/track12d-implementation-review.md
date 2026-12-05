# Track 12D implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-04
- review authority: PatchPilot Principal Systems Architect
- verdict: `ACQUISITION PLAN SEALED AWAITING OPERATOR APPROVAL`
- session: `intelligence-track-12d`
- acquisition-plan disposition: `acquisition-plan-sealed-awaiting-operator-approval`
- plan schema: `smollm3-acquisition-plan`
- plan version: `1.0.0`
- plan digest: `908b7e1082cd66225167d008256869dddfa16547566cd17963e6dfc4c6745aa0`
- operator-checkpoint digest: `a57b652ffcaa34d5abf8e4d54ebdd05964b20894d3f35a540dd7e4549a116240`
- plan status: `awaiting-operator-approval`
- `acquisitionPlanCreated`: true
- `operatorApproval`: `not-issued`
- `payloadTransferAuthorized`: false
- `acquisitionAuthorized`: false
- `candidateExecuted`: false
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12d-implementation-review.json](../../candidates/authorization/track12d-implementation-review.json). Its schema is [track12d-implementation-review.schema.json](../../schemas/track12d-implementation-review.schema.json). Its `reviewDigest` is `c5a58a2739180c79c3896bac2a05ca07defa5a3563a49f5272e7b0b7d2737199`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The session note is [track12d-acquisition-plan.md](track12d-acquisition-plan.md). The execution record is [intelligence-track-12d.md](../execution-records/intelligence-track-12d.md).

Bounded correction is the terminology clarification below. It does not change the plan digest or the checkpoint digest. Operator approval stays `not-issued`. Actual free space stays pending. Actual filesystem identity stays pending. No payload byte was transferred. No external root was created.

## Bound identities

- repository: `HuggingFaceTB/SmolLM3-3B-ONNX`
- revision: `583cadea149c60c0a737786f61ace5775e165d99`
- precision: `q4`
- format: `onnx`
- rendering protocol version: `patchpilot-rendering-protocol-1.0.0`
- rendering protocol digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`
- response-contract governance: `response-contract-governance-1.0.0`

The Track 12C acceptance stays `PATCHPILOT RENDERING PROTOCOL ADOPTED`. On that record, `acquisitionPlanCreated` stays false and `planDigest` stays `not-issued`.

## Inventory

The sealed plan contains exactly eight files and `2,854,440,223` logical bytes. Every file requires local streaming SHA-256.

| Path | Bytes | Upstream identity |
| --- | ---: | --- |
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | 56,919 | upstream digest unavailable; local SHA-256 mandatory |
| `chat_template.jinja` | 5,575 | local SHA-256 must equal `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` |
| `config.json` | 2,056 | upstream digest unavailable; local SHA-256 mandatory |
| `special_tokens_map.json` | 289 | upstream digest unavailable; local SHA-256 mandatory |
| `generation_config.json` | 182 | upstream digest unavailable; local SHA-256 mandatory |

## Network, transfer, and storage

Canonical immutable-revision URLs only. The initial host is `huggingface.co`. The expected delivery host is `us.aws.cdn.hf.co`. The observed delivery host at execution stays `pending`. An unexpected host stops before body acceptance. HTTPS only. The redirect limit is 1. Authentication, cookies, and signed URL persistence are prohibited. Transfer is serial. Automatic retries are 0. Resume is prohibited. Overwrite is prohibited. Connect timeout is 30 seconds. Header timeout is 120 seconds. Idle timeout is 120 seconds. Whole-file timeout is 2,700 seconds. The per-file hard maximum is the exact expected size. The aggregate hard maximum is `2,854,440,223` bytes.

Quarantine peak is `2,855,656,735` bytes. Verified steady state is `2,855,591,199` bytes. The free-space floor is `7,614,409,548` bytes. Copy transition peak is `10,468,849,771` bytes. Same filesystem is mandatory. Copy fallback is prohibited. Actual free bytes stay pending. Actual filesystem identity stays pending. No external root was created.

## State machine

Success states, in order: `planned`, `awaiting-operator-approval`, `approved`, `transferring`, `transferred`, `verifying`, `verified-unsealed`, `inspecting`, `load-proof-pending`, `load-proof-passed`, `sealed`, `promotion-ready`, `promoted`.

Terminal failure states: `approval-withheld`, `preflight-failed`, `transfer-rejected`, `size-mismatch`, `upstream-identity-mismatch`, `local-digest-mismatch`, `inventory-mismatch`, `external-data-escape`, `inspection-failed`, `custom-operator-unresolved`, `provider-unresolved`, `load-proof-failed`, `seal-failed`, `promotion-failed`, `cleanup-required`.

Attempt IDs are unique, non-reusable, and consumed after use. The plan digest does not include fresh entropy.

## Verification, inspection, and load proof

Verification requires the exact eight-file inventory, exact sizes, local streaming SHA-256 for all files, upstream identity matching where available, canonical template matching, JSON parsing without byte rewriting, and rejection of unexpected files, symlinks, hardlink escapes, devices, FIFOs, sockets, and path escapes.

Graph inspection occurs only after byte verification. It performs no Run. Opset, interface, initializers, external data, quantization operators, KV-cache, logits, dynamic dimensions, providers, and custom operators are recorded. The only permitted external-data locations are `model_q4.onnx_data` and `onnx/model_q4.onnx_data`. An absolute path, parent traversal, a colon-bearing path, an empty segment, or any other external-data name fails as `external-data-escape`. Unresolved custom operators or providers block load proof and promotion.

The candidate during graph inspection and no-Run load proof is a verified-unsealed quarantine candidate. The order is transfer, byte verification, verified-unsealed quarantine state, graph inspection, no-Run load proof, verification seal, promotion-ready, and atomic promotion.

No-Run load proof uses ONNX Runtime v1.31.1 and `CPUExecutionProvider` only. The dependency closure is exact and independently verified. Network is denied. Provider plugins are prohibited. Custom-op libraries are prohibited. The permitted act is session creation only. Run is mechanically prohibited. Session-creation success does not establish inference, memory suitability, schema compatibility, selection, or production readiness. `pinnedRuntimeVersionVerified` remains false until the observed load proof succeeds.

## Seal, promotion, recovery, and cleanup

A seal requires inventory closure, local and upstream identities, license and notice evidence, the canonical template, graph inspection, external-data confinement, no-Run load proof, cleanup, and immutable evidence. Promotion requires a valid seal. Promotion uses same-filesystem `renameat2` with `RENAME_NOREPLACE`. Destination preexistence is refused. Copy fallback is prohibited. The promoted artifact mode is `0500`. No promotion occurred.

File presence alone never establishes success. Partial files are rejected. Ambiguous state requires operator review. Consumed attempt IDs cannot be reused. Failure evidence is preserved. Cleanup is confined to the exact rejected or incomplete attempt root. Historical candidates, runtime artifacts, promoted artifacts, and committed evidence cannot be deleted. No cleanup occurred.

## Independent-review notes

1. Nonempty custom domains fail closed.
2. `reject_sensitive` is a bounded marker-list check over constant committed records and is not represented as a general secret scanner.
3. Transition arrays are bound through the plan digest.
4. Seal-before-promotion is enforced by the state machine.
5. The external-data allowlist contains exactly the two approved location strings.

Repository Contracts validates this review and does not call Run. The architecture notes are [smollm3-controlled-acquisition.md](../architecture/smollm3-controlled-acquisition.md), [quarantine-verification-and-sealing.md](../architecture/quarantine-verification-and-sealing.md), and [no-run-graph-and-load-proof.md](../architecture/no-run-graph-and-load-proof.md).
