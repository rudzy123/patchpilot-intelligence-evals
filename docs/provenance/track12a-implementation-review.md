# Track 12A implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-04
- review authority: PatchPilot Principal Systems Architect
- verdict: `FURTHER OFFICIAL EVIDENCE REQUIRED`
- readiness disposition: `further-official-evidence-required`
- deciding gate: `template-conflict-and-unsupported-render`
- candidate artifact: `HuggingFaceTB/SmolLM3-3B-ONNX`
- immutable revision: `583cadea149c60c0a737786f61ace5775e165d99`
- precision: `q4`
- format: `onnx`
- graph: `onnx/model_q4.onnx`
- external data: `onnx/model_q4.onnx_data`
- `acquisitionAuthorized`: false
- `empiricalScreenPassed`: false
- `pinnedRuntimeVersionVerified`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12a-implementation-review.json](../../candidates/authorization/track12a-implementation-review.json). Its schema is [track12a-implementation-review.schema.json](../../schemas/track12a-implementation-review.schema.json). Its `reviewDigest` is the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The analysis note is [track12a-acquisition-review.md](track12a-acquisition-review.md).

## Required inventory

Every required file still requires a local SHA-256 before any future promotion.

| Path | Published bytes | Git LFS SHA-256 |
|---|---:|---|
| `onnx/model_q4.onnx` | 300,023 | `bbb931d4f86cd3159af7de66a591b2263acccf80eb938c05dd89fff22baf051d` |
| `onnx/model_q4.onnx_data` | 2,842,501,120 | `0f0210cbef6a3eea54d19adff2d25e1626bce4ae5f22c34b9bd3067b1417a488` |
| `tokenizer.json` | 11,574,059 | `900d675a509dc23ad4df99adc7e70f83bab6e981578e2263362744e1cfac4ca2` |
| `tokenizer_config.json` | 56,919 | absent |
| `chat_template.jinja` | 5,575 | absent |
| `config.json` | 2,056 | absent |
| `special_tokens_map.json` | 289 | absent |
| `generation_config.json` | 182 | absent |

Required logical bytes are 2,854,440,223. The artifact ceiling is 8,589,934,592. Headroom is 5,735,494,369.

## License

The license outcome is `compatible`. The repository and model card state Apache-2.0. The repository is public and ungated. `LICENSE` and `NOTICE` are absent at the pinned revision. Notice preservation is required. The acceptable-use policy is `not-stated`. Component-specific conflicting terms were not found. Quantization-specific additional terms are not stated.

## Template conflict

The embedded tokenizer template is 5,573 bytes, SHA-256 `253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184`. Standalone `chat_template.jinja` is 5,575 bytes, SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`. The observed difference is two space bytes. `templatesAgree` is false. `materialConflict` is true. `templateBlocksPlanning` is true. `strftime_now` is reachable on the default rendering path. Deterministic rendering currently requires a frozen clock or a publisher-grounded path that avoids `strftime_now`. Track 12A selects no canonical template byte string.

The two-byte difference is not declared semantically different. It is a protocol-identity conflict because exact authoritative bytes have not been selected and deterministic rendering has not been proven.

## Tokenizer and special tokens

The tokenizer class is `PreTrainedTokenizerFast`. `tokenizer.json` was not downloaded. `model_max_length` is 131,072. Config `max_position_embeddings` is 65,536. EOS ID 128012 is `<|im_end|>`. BOS ID 128000 is unset on the tokenizer. Pad ID 128004 maps in configuration to `<|finetune_right_pad_id|>`, while the tokenizer pad string is `<|im_end|>`. `response_template` is present and does not establish PatchPilot response-schema compliance. `trust_remote_code` is false. Repository Python files are 0. No custom kernel or custom operator was identified.

## Graph and runtime

The graph was not loaded. Pinned configuration evidence records 36 layers, 16 query heads, 4 KV heads, hidden size 2,048, derived head dimension 128, vocabulary size 128,256, torch dtype `bfloat16`, external-data format true, and `use_cache` false. That configuration evidence is not graph authority. Twenty-two graph properties stay unresolved, including opset, the exact tensor interface, quantization operators, KV names and dtype, custom domains, provider requirements, and external-data path confinement. Code examples and other precision variants are not graph authority.

Runtime classification against ONNX Runtime v1.31.1 and `CPUExecutionProvider` is `plausible-requires-load-proof`. `pinnedRuntimeVersionVerified` stays false. A load proof is required. A new runtime is not required. Exact graph inspection and a no-Run load proof are required before promotion.

## Delivery, storage, and memory

The initial host was `huggingface.co`. The observed delivery host was `us.aws.cdn.hf.co` over HTTPS, with one redirect. The initial status was 302 and the delivery status was 200. Content lengths matched the published sizes. `accept-ranges` was `bytes`. `x-linked-etag` matched the Git LFS SHA-256. Temporary signed query parameters are not retained. Payload body bytes saved are 0. The tokenizer payload was not downloaded. A regional delivery-host residual remains.

Metadata and seal bytes are 1,216,512. Transfer temporary bytes are 0 under streaming into quarantine. The quarantine peak is 2,855,656,735. Verified steady state is 2,855,591,199. The rename transition peak and free-space floor are 7,614,409,548. The copy transition peak is 10,468,849,771, and copy fallback stays prohibited. Machine free space was not observed. The historical candidate remains 4,717,588,977 bytes. Promoted runtime plus retained archive remains 41,098,300 bytes. No historical artifact was deleted or changed.

Both the 4,096-token and 8,192-token classifications are `insufficient-evidence`. Estimated KV bytes at 4,096 are 301,989,888 for float16 and 603,979,776 for float32. Estimated KV bytes at 8,192 are 603,979,776 for float16 and 1,207,959,552 for float32. The exact parameter count is unresolved. KV dtype is unresolved. The q4 file size is not treated as resident weight memory. A later controlled load and memory proof remains mandatory.

## Proportionality and later evidence

Proportionality stays `withheld-pending-template-resolution`. The manifest is closed. Storage is within the committed profile. Runtime class stays `plausible-requires-load-proof`. Graph metadata stays unresolved. Memory stays `insufficient-evidence`. The response-contract empirical screen is required and has not passed. Acquisition planning is not authorized.

A future bounded evidence-resolution Session must select one authoritative template byte string, govern embedded-versus-standalone priority, prove deterministic synthetic rendering, bind or avoid `strftime_now`, and resolve the pad-token disagreement. That Session creates no payload-transfer authority. Mutable `main` stays nonauthoritative drift evidence. This acceptance does not create that Session, an acquisition plan, a plan digest, an approval, a cache, a quarantine root, a verified root, or a result root.

Repository Contracts validates this review and does not call Run.
