# Track 12A pinned inventory

The pinned revision publishes 24 siblings. All 24 are classified. The offline q4 set is:

- `onnx/model_q4.onnx` and `onnx/model_q4.onnx_data`, required runtime payloads
- `tokenizer.json`, required tokenizer payload
- `config.json`, `generation_config.json`, `tokenizer_config.json`, and `special_tokens_map.json`, required configuration
- `chat_template.jinja`, required template

`README.md` is optional documentation. `.gitattributes` and every other precision file are not required. fp16, fp32, int8, uint8, q4f16, bnb4, and the default fp32 pair do not enter the q4 logical sum.

Git LFS SHA-256 values are present for the payloads. The API listing does not include an Xet hash. Local SHA-256 remains mandatory before promotion. `tokenizer.json` is 11574059 bytes, above the 1048576 byte metadata ceiling, so its body was not fetched. `LICENSE` and `NOTICE` are absent from the tree.

The record is [pinned-artifact-inventory.json](../../candidates/discovery/pinned-artifact-inventory.json).
