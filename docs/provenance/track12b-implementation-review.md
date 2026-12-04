# Track 12B implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-04
- review authority: PatchPilot Principal Systems Architect
- verdict: `PROTOCOL OVERRIDE REVIEW REQUIRED`
- readiness disposition: `protocol-override-review-required`
- candidate artifact: `HuggingFaceTB/SmolLM3-3B-ONNX`
- immutable revision: `583cadea149c60c0a737786f61ace5775e165d99`
- precision: `q4`
- format: `onnx`
- canonical template selected: false
- protocol identity sealed: false
- override required: true
- reasoning mode fixed: false
- authorized reasoning mode: `not-fixed`
- `acquisitionPlanningAuthorized`: false
- `acquisitionAuthorized`: false
- `payloadTransferAuthorized`: false
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12b-implementation-review.json](../../candidates/authorization/track12b-implementation-review.json). Its schema is [track12b-implementation-review.schema.json](../../schemas/track12b-implementation-review.schema.json). Its `reviewDigest` is `2e14162df4acdb2137b803b1c3c33a8650a25220ad2bd03ab52dd0a6bbb9e824`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The analysis note is [track12b-template-authority-resolution.md](track12b-template-authority-resolution.md).

## Template identities

The embedded tokenizer template is 5,573 bytes, SHA-256 `253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184`. Standalone `chat_template.jinja` is 5,575 bytes, SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`.

The standalone representation inserts two bytes, `0x20 0x20`, at offset 1229, line 35, column 1. Normalization was not performed. The classification is `identity-significant-not-rendering-significant`. A semantic difference is not declared. Rendered bytes for the committed fixtures are unaffected.

Each file has 91 LF bytes, 0 CR bytes, and 0 CRLF sequences. The BOM is absent. The final newline is absent. Both texts are NFC, and NFC does not make them equal.

## Precedence

Pinned publisher precedence is `not-established`. The pinned README does not select a representation. Transformers 4.47.0 and 4.53.3 standalone-file precedence was observed. That precedence is library behavior, not publisher intent. The library is not ONNX Runtime and is not a project dependency. `generation_config.json` records export metadata `transformers_version` `4.54.0.dev0`. Library precedence is not adopted. Mutable `main` is drift evidence only.

## Clock and reasoning mode

The sole call is `strftime_now("%d %B %Y")`. Eleven non-override fixtures reach it. `/system_override` does not. When the function is absent, those eleven paths fail with `clock-denied`. Host clock, host timezone, and host locale were not used.

The evaluated frozen-clock candidate is instant `2026-01-01T00:00:00Z`, timezone `UTC`, locale `C`, format `%d %B %Y`, and output `01 January 2026`. It stays unadopted. Unapproved formats are rejected. Deterministic rendering under the candidate was demonstrated. Publisher semantics are not established as preserved. A protocol override stays required.

The publisher default when `enable_thinking` is omitted is `/think`. `/no_think` is supported. The README sample uses `/no_think` and is not mandatory. `/system_override` was not selected. The reasoning mode stays unfixed and the authorized mode stays `not-fixed`. `/no_think` is a likely product-safe preference and remains pending a separate protocol-override decision.

## Fixtures

Twelve fixtures were rendered on both exact templates, twice per template. Every repeat was deterministic. Embedded and standalone outputs are byte-identical for every fixture. The first differing rendered offset is null for every fixture. Hidden normalization is false. Token-level equivalence is not claimed.

| Fixture | Bytes | SHA-256 |
| --- | ---: | --- |
| `user-only` | 1,384 | `0c77c5ef3e2168c8824c58aa385839fbc3280135665e55381d73242bd6a659d8` |
| `system-and-user` | 264 | `763083c99ac4fc810f8666bd8d84f5b5d68bb97a94704e5e022ecf8a1bfa5207` |
| `explicit-think` | 264 | `eb983f6803274d303fc2d10c7cbffc28ff152e15edc82f8d0b059b71fc338983` |
| `explicit-no-think` | 285 | `433d2c5b338f8df59320d8f3d9433b6def083fad7802b9e28f41bbdaf4049ea9` |
| `system-override` | 157 | `801b92f6a707a945ecd7369bc887a155de346ff9ce3048147a32f2b56e531495` |
| `tool-definition` | 2,029 | `06c8b02a7e7cc1264e979bde9a28d8cc524681a4bf250276485b449a6f9c9c48` |
| `tool-call` | 1,417 | `500d6f55038183bde8583a568f45e0da0c0bc992db0c6d9f14db8f76cda748ce` |
| `tool-response` | 1,533 | `835a1d2169a95fb2e113dd0dd420a02ab64066991391d831f975dff18af9c7b5` |
| `response-contract` | 323 | `a4aa56d21bec064c807d4c2d5813f807cc87d083fdf5c85564f4417114970b97` |
| `missing-system` | 1,385 | `ad8b87b853df94b0783b764760787f9fb415e6688a80e1830ff236cfed8963aa` |
| `empty-tools` | 1,385 | `3a6064e044c1d42cd98f53e11869d172129a6e5a5d2bb93810ae319c4332855a` |
| `date-sensitive-default` | 1,385 | `28cd715c4e56ac058a7ae2b4eb780cf1a59c19a09ed656ade675a02dde2b1ae4` |

## Renderer and tokens

A bounded interpreter was used. Jinja2 is not a project or test dependency. The interpreter has no filesystem, environment, network, subprocess, import, or reflection access, and no host-clock fallback. Undefined names in conditionals are falsy. Interpolation of undefined values is prohibited. This boundary is diagnostic. It is not a claim of arbitrary Jinja or Transformers equivalence. A future override must bind the exact renderer version and undefined-variable policy.

EOS ID 128012, string `<|im_end|>`, is `sources-agree`. BOS ID 128000 has added-token string `<|begin_of_text|>`. The tokenizer BOS is null, and BOS prepend behavior is unresolved. Pad ID 128004 has added-token content `<|finetune_right_pad_id|>`. The tokenizer pad token and the `special_tokens_map` pad token are `<|im_end|>`. Padding side is absent. Pad authority is unresolved. A pad override is not required. A batch-size-1 all-ones attention mask does not require writing a pad ID. `tokenizer.json` was not downloaded. Token-level equivalence is not established.

Current `main` template hashes matched the pin when observed. Mutable `main` stays nonauthoritative. `response_template` at the pin does not establish PatchPilot response-schema compliance. Later response-template or parsing changes cannot be imported into the pinned protocol.

## Later protocol override

A later protocol-override review must decide, prospectively and explicitly:

1. one exact template byte string, without normalization;
2. whether standalone-file library precedence is adopted as a PatchPilot rule;
3. whether the fixed UTC and locale C clock policy is adopted;
4. one reasoning mode, with `/no_think` as a likely preference and not a predetermined choice;
5. the exact bounded renderer version and undefined-variable behavior;
6. approved custom globals and format strings;
7. pad behavior for batch-size-1 screening without inventing token mappings;
8. the complete protocol-rendering identity digest;
9. whether these choices authorize acquisition planning in principle.

That later override is a PatchPilot-controlled protocol identity. It is not a claim of unmodified publisher-template authority. This acceptance does not authorize acquisition planning. It does not create a plan, a plan digest, an approval, a cache, a quarantine root, a verified root, or a result root.

Repository Contracts validates this review and does not call Run.
