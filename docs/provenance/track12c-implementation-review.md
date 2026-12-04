# Track 12C implementation review

Review status is `accepted-by-principal-systems-architect`.

Recorded acceptance:

- review date: 2026-12-04
- review authority: PatchPilot Principal Systems Architect
- verdict: `PATCHPILOT RENDERING PROTOCOL ADOPTED`
- session: `intelligence-track-12c`
- candidate artifact: `HuggingFaceTB/SmolLM3-3B-ONNX`
- immutable revision: `583cadea149c60c0a737786f61ace5775e165d99`
- precision: `q4`
- format: `onnx`
- rendering protocol disposition: `patchpilot-rendering-protocol-adopted`
- protocol version: `patchpilot-rendering-protocol-1.0.0`
- protocol digest: `0e85cce73d944374958a93aac30b75f392e8fe628be74bdaf2c5660d89c5d4cd`
- canonical template selected: true
- clock policy adopted: true
- reasoning mode fixed: true
- protocol identity sealed: true
- acquisition-planning readiness: `controlled-acquisition-planning-authorized-in-principle`
- `acquisitionPlanningAuthorized`: false
- `acquisitionPlanCreated`: false
- `planDigest`: `not-issued`
- `operatorApproval`: `not-issued`
- `acquisitionAuthorized`: false
- `payloadTransferAuthorized`: false
- `empiricalScreenPassed`: false
- `weightedScore`: null
- `selectionOutcome`: `no-selection`
- `calibrationStatus`: `not-approved`
- `comparisonWinner`: null
- `productionReady`: false

The structured record is [track12c-implementation-review.json](../../candidates/authorization/track12c-implementation-review.json). Its schema is [track12c-implementation-review.schema.json](../../schemas/track12c-implementation-review.schema.json). Its `reviewDigest` is `a10d88cf6eefc9ba8c6198a2bfb8db823e945f8726b49952c46098cecca6ea12`, the SHA-256 of the canonical record with that field removed, produced by `review_digest`. The session note is [track12c-rendering-protocol-review.md](track12c-rendering-protocol-review.md). The execution record is [intelligence-track-12c.md](../execution-records/intelligence-track-12c.md).

The seven decision records stay sealed. The override and readiness records keep `reviewStatus` `pending-principal-architect-review`. This acceptance does not rewrite them. Bounded corrections are none.

## Canonical template

The selected source is the pinned standalone `chat_template.jinja` at `candidates/discovery/pinned-standalone-chat-template.jinja`. It is 5,575 bytes, SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`. Precedence is `patchpilot-standalone-first`. Precedence authority is PatchPilot policy. Publisher intent is not claimed. Publisher precedence is not established. The template is not adopted as an unmodified publisher protocol. Normalization was not performed. Whitespace collapse is prohibited. CRLF conversion is prohibited.

The embedded template remains historical evidence: 5,573 bytes, SHA-256 `253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184`. The standalone representation inserts `0x20 0x20` at offset 1229. Rendered output across the committed fixtures has no difference. Track 12B historical canonical selection stays false. Track 12B historical protocol identity stays unsealed.

## Clock

The adopted policy is `fixed-render-clock-1.0.0`. The fixed instant is `2026-01-01T00:00:00Z`. The timezone is `UTC`. The locale is `C`. The approved format is `%d %B %Y`. The rendered value is `01 January 2026`. Host clock, host timezone, and host locale fallback stay false. An absent clock is `clock-denied`. An unapproved format is `clock-format-denied`. A non-UTC timezone or a non-C locale is `host-clock`. The policy does not preserve unmodified publisher semantics. It is a PatchPilot-controlled protocol.

## Reasoning mode

The authorized mode is `/no_think`. `enable_thinking` is false. The publisher default `/think` remains a recorded fact. An ordinary system override is prohibited. An omitted or unfixed mode is `unfixed-mode`. A `/think` request is `think-mode`. A system override is `system-override`. The `system-override` fixture stays `rendering-regression-only`. The product rationale is bounded schema-oriented output for the Finding Explanation Assistant without requesting or retaining chain-of-thought-like material.

## Renderer

The module is `patchpilot_intelligence_evals.bounded_template_renderer`. The contract version is `bounded-renderer-contract-1.0.0`. The source SHA-256 is `a4c9d4eabab4a06558d512b5f2959be80f2c06e2f98f8a360b562f8787e90237`. The supported-subset identity is `6270a4391164bc456390701ebf460db0da2929ce928781b58998cde84534901f`. Approved globals are `add_generation_prompt`, `enable_thinking`, `messages`, `namespace`, `strftime_now`, and `tools`. The approved filter is `tojson`. Undefined names in conditionals are false. Undefined interpolation is `rendering-failure`. An unsupported include is `unsupported-template-language`. Filesystem, environment, network, subprocess, import, reflection, and host-clock access stay false. Arbitrary Jinja equivalence is false. Transformers equivalence is false.

## Tokens, padding, and fixtures

EOS ID `128012`, token `<|im_end|>`, is authoritative. BOS ID `128000`, token `<|begin_of_text|>`, has unresolved prepend behavior and is not injected. Batch size is 1. The attention mask is all ones. Pad positions are none. A pad ID is not written. General padding authority stays unresolved. Padding side stays unresolved. EOS-as-pad is not adopted. No mapping is invented. Graph-interface confirmation, token-level proof, and runtime verification stay false.

The residuals `bos-prepend`, `general-padding`, `graph-interface-load-proof`, and `token-level-equivalence` stay explicit. They do not block preparation of a later batch-size-1 acquisition plan. They do block broader batching and production claims.

Twelve fixtures were reproduced from the sealed Track 12C protocol identity. Embedded and standalone outputs are byte-identical. The role is `rendering-regression-only`. Token-level equivalence, model behavior, and response-schema compliance are not established.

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

## Response contract and acquisition boundary

The response-contract governance digest is `d919a7b13e7963131d3a609f33bd67ed5868203bf9fc48d8872ce4ec91d6ffab`. The output schema digest is `65bee47e19f1304f668b21dfddc34174dbdcb111d6d14ebdfd0757957d8c3b58`. The empirical screen is still required. The six-of-six schema-valid pass rule is unchanged. One fully attributed candidate-output failure is a mandatory failure.

Preparation of a later acquisition-plan Session is authorized in principle. Current acquisition planning stays unauthorized. No acquisition plan, plan digest, or operator approval is issued. Payload transfer, graph load, a model session, and inference stay unauthorized. Candidate selection stays false. Production use stays false.

Repository Contracts validates this review and does not call Run.
