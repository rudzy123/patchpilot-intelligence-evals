# Pinned template authority

Track 12B reviews the two pinned chat-template byte strings for `HuggingFaceTB/SmolLM3-3B-ONNX` revision `583cadea149c60c0a737786f61ace5775e165d99`, precision `q4`, format `onnx`. The session is review-only. Payload bytes saved stay `0`.

The decoded embedded template is 5,573 bytes, SHA-256 `253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184`. The standalone `chat_template.jinja` is 5,575 bytes, SHA-256 `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec`. One JSON decoding of the embedded `chat_template` string reproduces the embedded bytes. The difference survives that decoding.

The standalone file inserts two `0x20` bytes at offset 1229, line 35, column 1. Both files use LF, have no CR, no CRLF, no BOM, and no final newline. Both are already NFC, and NFC does not make them equal. The difference is identity-significant. The twelve synthetic fixtures render byte-identical output, so the difference is not rendering-significant. Neither body is normalized, trimmed, or reserialized into the other.

Publisher precedence is `not-established`. The pinned README does not name a winning file. `library_name` is `transformers.js`. The ONNX sample calls `AutoTokenizer.from_pretrained` without a library version or a revision pin, and its system content is the example string `/no_think`.

Runtime precedence is separate. Transformers v4.47.0 `src/transformers/tokenization_utils_base.py` lines 2102–2106 load an independent `chat_template.jinja` ahead of `tokenizer_config.json`. The same override is present at v4.53.3 lines 2084–2099. That loader is library behavior. It is not publisher intent, it is not ONNX Runtime, and it is not a project dependency. `generation_config.json` records `transformers_version` `4.54.0.dev0` as export metadata, not a release pin. Relying on the loader would create a dependency boundary. `canonicalTemplateSelected` stays false.

The disposition is `protocol-override-review-required`. Acquisition planning stays unauthorized. The Track 12A readiness record stays `further-official-evidence-required` with deciding gate `template-conflict-and-unsupported-render`.

The evidence record is [pinned-template-evidence.json](../../candidates/discovery/pinned-template-evidence.json). The byte record is [template-byte-difference.json](../../candidates/discovery/template-byte-difference.json). The decision is [template-authority-decision.json](../../candidates/discovery/template-authority-decision.json). Rendering is [deterministic-template-rendering.md](deterministic-template-rendering.md). The clock is [template-clock-policy.md](template-clock-policy.md). Tokens are [tokenizer-special-token-authority.md](tokenizer-special-token-authority.md). Track 12A stays [pinned-artifact-acquisition-readiness.md](pinned-artifact-acquisition-readiness.md).
