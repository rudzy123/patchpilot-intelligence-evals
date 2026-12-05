# Artifact route classes

Track 12F separates delivery routes by artifact class. A redirect loop is a revisit of one normalized request identity in the same file's chain. Same-host recurrence is not, by itself, a loop.

Normalization lowercases the scheme and host, uses the effective port, removes dot segments, keeps the query for the in-memory comparison, and drops the fragment. A durable record stores a query-shape classification and never a signed query value.

## LFS payload

The class covers `onnx/model_q4.onnx`, `onnx/model_q4.onnx_data`, and `tokenizer.json`.

The sealed observation is one HTTPS `302` from the immutable `huggingface.co` revision URL to the exact terminal host `us.aws.cdn.hf.co`, then `200`. The terminal path is an object path under the sealed prefix and namespace. Its final segment equals the response ETag. The content length equals the inventory size. The signed query is redacted.

## Git metadata

The class covers `tokenizer_config.json`, `chat_template.jinja`, `config.json`, `special_tokens_map.json`, and `generation_config.json`.

The sealed observation is one same-host HTTPS `307` on `huggingface.co`, then `200`. The terminal path still binds the repository, revision, and artifact path. The query is a non-credential ETag binding and is not persisted.

## Failure codes

`redirect-loop`, `redirect-limit`, `route-class-mismatch`, `unexpected-host`, `scheme-downgrade`, `path-identity-mismatch`, `content-length-mismatch`, and `terminal-status` are distinct. Host comparison is exact. No class authorizes a suffix or an arbitrary subdomain.

A later GET revalidates every hop against the sealed class before any body byte is accepted. The zero-body record is [acquisition-route-evidence.json](../../candidates/authorization/acquisition-route-evidence.json). The plan is [smollm3-corrected-acquisition-plan.md](../operations/smollm3-corrected-acquisition-plan.md).
