# Track 12B template comparison

Retrieval on 2026-12-04 stayed inside the Track 12A ceilings: 1,048,576 bytes per file and 8,388,608 bytes total. Session retrieval is 78,306 bytes. The graph, external data, and `tokenizer.json` were not downloaded. No repository was cloned and no gated terms were accepted.

| File | Bytes | SHA-256 | Committed |
| --- | ---: | --- | --- |
| `chat_template.jinja` | 5,575 | `6f8839eb2d251bfcd822dd9381cab97607e488ba4d18fbbb40560bf506e2a9ec` | yes |
| decoded `chat_template` | 5,573 | `253c00397aa9da8a7409f97e9542c5e0bec8b03c78fb9b7cf230bf40a27b4184` | yes |
| `tokenizer_config.json` | 56,919 | `0f0673f9fa75dec75a5a4355187a9b5da6a07416cfd9f2b3b39e2a7f0d8d59d6` | no |
| `config.json` | 2,056 | `785178cae2140c0fe64dd7cf1f8ddb12c79f180661643ed6f08900960f261745` | no |
| `generation_config.json` | 182 | `3458d62b3f9654f4bbe285223b0f4e5a1e67cae61c92bb6aeaadf04468bf9e01` | no |
| `special_tokens_map.json` | 289 | `12403efb970f069ba62ddf3b66166a27254be4a198166b61ad1ee604bd3a4515` | no |
| `README.md` | 13,285 | `1dc73e723e91d80e72a6c6f40038df57ec38eeede26bfe697adda2e5f265f95b` | no |

The committed bodies are the raw standalone file and the decoded embedded template. A one-key JSON wrapper exists only to prove JSON decoding. The full tokenizer config and README are not committed.

Both files have 91 LF bytes, 0 CR bytes, no BOM, and no final newline. The sole difference is an insert of two spaces into the standalone file at offset 1229. Class `identity-significant-not-rendering-significant`. `renderedBytesAffected` stays false.

The sealed comparison is [template-byte-difference.json](../../candidates/discovery/template-byte-difference.json). Authority is [pinned-template-authority.md](../architecture/pinned-template-authority.md).
