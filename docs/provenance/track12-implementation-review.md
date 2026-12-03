# Track 12 implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-03
- review authority: PatchPilot Principal Systems Architect
- discovery session: `intelligence-track-12`
- verdict: `ONE FINALIST RECOMMENDED FOR ACQUISITION REVIEW`
- `discoveryDisposition`: `one-finalist-recommended-for-acquisition-review`
- `governanceVersion`: `response-contract-governance-1.0.0`
- source retrieval date: 2026-12-02
- landscape candidate-artifact identities: 2
- exclusions preserved: true
- shortlist entries: 2
- recommended finalists: 1
- `acquisitionAuthorized`: false
- `empiricalScreenPassed`: false
- `selected`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12-implementation-review.json](../../candidates/authorization/track12-implementation-review.json). Its schema is [track12-implementation-review.schema.json](../../schemas/track12-implementation-review.schema.json). Its `reviewDigest` is the SHA-256 of the canonical record with that field removed, produced by `review_digest`.

## Recommended finalist

The approved identity is `HuggingFaceTB / HuggingFaceTB/SmolLM3-3B-ONNX / 583cadea149c60c0a737786f61ace5775e165d99 / q4 / onnx`.

- publisher: HuggingFaceTB
- repository: `HuggingFaceTB/SmolLM3-3B-ONNX`
- immutable revision: `583cadea149c60c0a737786f61ace5775e165d99`
- precision: `q4`
- format: `onnx`
- graph: `onnx/model_q4.onnx`
- external data: `onnx/model_q4.onnx_data`
- discovery score: 94
- license outcome: `compatible`
- pre-acquisition response-contract outcome: `requires-empirical-screening`
- official artifact availability: `official-ready`
- estimated logical artifact status: `within-ceiling`
- estimated 8,192-token resident status: `plausibly-within-ceiling`
- remote-code requirement: none identified for the approved artifact path
- hosted inference required: false
- conversion required: false
- acquisition authorized: false

The published sizes and the resident figure are upstream listings and deterministic estimates. `locallyObserved` stays false. `estimatesAreObserved` stays false.

## Second shortlist identity

The fp16 identity uses the same official repository and the same revision. Its precision is `fp16`, its format is `onnx`, and its discovery score is 93. It is a distinct candidate-artifact identity. It is not the recommended finalist. `selected` stays false.

The q4 files and the fp16 files are not combined. Evidence from one precision does not establish the other.

## Preserved exclusions

The official fp32 ONNX identity at the same revision publishes 12,334,174,552 graph-plus-external-data bytes. The logical artifact ceiling is 8,589,934,592 bytes. That identity stays excluded because the artifact ceiling is exceeded.

- Qwen3-1.7B: no publisher ONNX graph found
- Granite-3.3-2B-Instruct: no publisher ONNX graph found
- Phi-4-mini-instruct: publisher modeling Python creates a remote-code or custom-modeling review boundary
- LFM3-1.7B: distinct from the historical candidate; the license conditions commercial use on a revenue threshold, and the ONNX revision publishes publisher Python
- `LiquidAI/LFM2.5-1.2B-Instruct`: historical closed candidate, unscored and execution-ineligible
- `gemma-3`, `olmo-2`, `qwen2.5`, and `smollm2`: prior-family exclusions remain preserved

Excluded rows stay unscored. Mandatory exclusions precede discovery scoring.

## Structured output

Official tool-calling evidence is positive pre-acquisition evidence. It does not establish model-native compliance with the PatchPilot response schema. Provider-enforced or runtime-constrained output is not equivalent to independent model compliance. The mandatory six-run empirical screen remains required. A pass still requires six of six schema-valid responses. One fully attributed candidate-output schema failure remains a mandatory failure. `empiricalScreenPassed` stays false.

## Unresolved acquisition-review prerequisites

1. Verify the approved immutable revision and complete file inventory.
2. Obtain exact published file sizes and SHA-256 identities.
3. Verify license and notice files at the pinned revision.
4. Verify tokenizer, template, configuration, and special-token co-revision.
5. Verify graph opset, input and output metadata, external-data references, and KV-cache tensor behavior.
6. Verify CPU execution-provider compatibility.
7. Verify whether the existing ONNX Runtime v1.31.1 can be reused.
8. Verify that no provider library, custom operator, remote code, network load, or runtime download is required.
9. Replace estimated artifact and memory values only with observed values after controlled acquisition.
10. Require a later Principal Architect-controlled acquisition plan and operator checkpoint before any payload transfer.

`pinnedRuntimeVersionVerified` stays false. `planDigest` stays `not-issued`. `operatorApproval` stays `not-issued`. `acquisitionAttempt` stays `not-created`. `externalCacheMutation` stays false. `modelPayloadDownloaded` stays false. `runtimePayloadDownloaded` stays false. `conversionPerformed` stays false. `quantizationPerformed` stays false. `candidateExecuted` stays false.

## Historical authority

The Track 11A future-discovery record stays the pre-Track-12 authority state. `discoveryBegun` stays false on that record. This review does not rewrite it. The Track 11A review digest stays `b56791901f77a4d7504afd5d9dce5c4c296872695c82ec29f80b36f27f8bbb5e`. The future-discovery identity digest stays `b2b796d5a905b24981f98e15d43afde495fbf47db9dcdc340e8452fed57e1d0c`.

The discovery-session state is the Track 12 landscape, where `researchBegun` is true. The session note is [track12-candidate-discovery.md](track12-candidate-discovery.md).

Repository Contracts validates this review and does not call Run.
